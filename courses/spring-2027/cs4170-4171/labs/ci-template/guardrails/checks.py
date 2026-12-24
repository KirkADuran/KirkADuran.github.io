"""The six guardrail checks. Each returns a Report; none of them edits files.

syntax        compile every Python file (standard library)
types         mypy, configured by guardrails/mypy.ini
lint          ruff, configured by guardrails/ruff.toml
architecture  import rules from guardrails/architecture.json (standard library)
secrets       credential patterns across the repository (standard library)
tests         the application's unittest suite (standard library)
"""

import ast
import json
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass
from fnmatch import fnmatch
from pathlib import Path
from typing import Callable, Dict, Iterator, List, Optional, Set, Tuple

from report import Finding, Report

HERE = Path(__file__).resolve().parent


@dataclass
class Context:
    root: Path  # repository root (the working directory)
    app: Path  # application directory, e.g. reference-app
    config: Dict

    def rel(self, path: Path) -> str:
        try:
            return path.resolve().relative_to(self.root.resolve()).as_posix()
        except ValueError:
            return path.as_posix()


def python_files(ctx: Context) -> Iterator[Path]:
    for path in sorted(ctx.app.rglob("*.py")):
        if not any(part in SKIP_DIRS for part in path.parts):
            yield path


SKIP_DIRS = {".git", "__pycache__", ".mypy_cache", ".ruff_cache", ".venv", "venv", "node_modules", "guardrails-reports"}


def _missing_tool(check: str, tool: str) -> Report:
    return Report(check, "error", f"{tool} is not installed", [
        Finding("tool-missing", f"{tool} was not found on PATH.", hint="pip install -r guardrails/requirements.txt"),
    ])


# ---------------------------------------------------------------- syntax

def syntax(ctx: Context) -> Report:
    findings = []
    files = list(python_files(ctx))
    for path in files:
        try:
            compile(path.read_text(encoding="utf-8"), str(path), "exec")
        except SyntaxError as err:
            findings.append(Finding("syntax-error", err.msg, ctx.rel(path), err.lineno or 0, "Fix the syntax before any other check can trust this file."))
    status = "fail" if findings else "pass"
    return Report("syntax", status, f"{len(findings)} syntax errors in {len(files)} files", findings)


# ---------------------------------------------------------------- types

MYPY_LINE = re.compile(r"^(?P<path>[^:\n]+):(?P<line>\d+)(?::\d+)?: error: (?P<message>.*?)(?:\s+\[(?P<code>[\w-]+)\])?$")


def types(ctx: Context) -> Report:
    mypy = shutil.which("mypy")
    if not mypy:
        return _missing_tool("types", "mypy")
    targets = [name for name in ctx.config.get("type_targets", ["."]) if (ctx.app / name).exists()]
    command = [mypy, "--config-file", str(HERE / "mypy.ini"), "--no-error-summary", "--show-column-numbers", *targets]
    done = subprocess.run(command, cwd=ctx.app, capture_output=True, text=True)
    findings = []
    for line in done.stdout.splitlines():
        match = MYPY_LINE.match(line.strip())
        if match:
            code = match["code"] or "error"
            hint = "See the syntax check." if code == "syntax" else "Make the types agree; do not silence the error with an ignore comment."
            findings.append(Finding(f"mypy-{code}", match["message"], ctx.rel(ctx.app / match["path"]), int(match["line"]), hint))
    if done.returncode not in (0, 1) and not findings:
        return Report("types", "error", "mypy did not run", [Finding("tool-error", (done.stderr or done.stdout).strip()[:500])], "mypy " + " ".join(targets))
    status = "fail" if findings or done.returncode else "pass"
    return Report("types", status, f"{len(findings)} type errors", findings, "mypy " + " ".join(targets))


# ---------------------------------------------------------------- lint

def lint(ctx: Context) -> Report:
    ruff = shutil.which("ruff")
    if not ruff:
        return _missing_tool("lint", "ruff")
    command = [ruff, "check", "--config", str(HERE / "ruff.toml"), "--output-format", "json", "--no-cache", "."]
    done = subprocess.run(command, cwd=ctx.app, capture_output=True, text=True)
    try:
        items = json.loads(done.stdout or "[]")
    except json.JSONDecodeError:
        return Report("lint", "error", "ruff did not run", [Finding("tool-error", (done.stderr or done.stdout).strip()[:500])], "ruff check")
    findings = [
        Finding(
            f"ruff-{item.get('code') or 'syntax'}", item["message"], ctx.rel(Path(item["filename"])),
            (item.get("location") or {}).get("row", 0), (item.get("fix") or {}).get("message") or "",
        )
        for item in items
    ]
    return Report("lint", "fail" if findings else "pass", f"{len(findings)} lint findings", findings, "ruff check")


# ---------------------------------------------------------------- architecture

def _module_name(package_root: Path, path: Path) -> str:
    parts = list(path.relative_to(package_root.parent).with_suffix("").parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def _imports(module: str, is_package: bool, tree: ast.AST, known: Set[str]) -> Iterator[Tuple[str, int]]:
    """Yield (imported module, line). `from a import b` yields a.b when b is a module, else a."""
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                yield alias.name, node.lineno
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            if node.level:
                anchor = module.split(".") if is_package else module.split(".")[:-1]
                anchor = anchor[: len(anchor) - (node.level - 1)]
                base = ".".join(anchor + ([base] if base else []))
            for alias in node.names:
                yield (f"{base}.{alias.name}" if f"{base}.{alias.name}" in known else base), node.lineno


def _within(name: str, prefix: str) -> bool:
    return name == prefix or name.startswith(prefix + ".")


def architecture(ctx: Context) -> Report:
    rules_path = HERE / "architecture.json"
    spec = json.loads(rules_path.read_text(encoding="utf-8"))
    package_root = ctx.app / spec["package"]
    if not package_root.is_dir():
        return Report("architecture", "error", f"no package {spec['package']} in {ctx.rel(ctx.app)}")
    modules: Dict[str, Path] = {}
    edges: Dict[str, Set[str]] = {}
    findings = []
    for path in sorted(package_root.rglob("*.py")):
        if "__pycache__" in path.parts:
            continue
        modules[_module_name(package_root, path)] = path
    for module, path in modules.items():
        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:
            continue  # the syntax check reports it
        edges[module] = set()
        seen: Set[Tuple[str, str]] = set()
        for imported, line in _imports(module, path.name == "__init__.py", tree, set(modules)):
            if imported in modules and imported != module:
                edges[module].add(imported)
            for rule in spec["rules"]:
                if not any(_within(module, source) for source in rule["modules"]):
                    continue
                if any(_within(imported, allowed) for allowed in rule.get("allow", [])):
                    continue
                target = next((f for f in rule["forbid"] if _within(imported, f)), None)
                if target and (rule["id"], target) not in seen:
                    seen.add((rule["id"], target))
                    findings.append(Finding(rule["id"], f"{module} imports {imported}. {rule['why']}", ctx.rel(path), line, rule.get("hint", "")))
    if spec.get("no_cycles", True):
        for cycle in _cycles(edges):
            first = cycle[0]
            findings.append(Finding("import-cycle", " -> ".join(cycle + [first]), ctx.rel(modules[first]), 0, "Break the cycle by moving the shared code into the lower layer."))
    summary = f"{len(findings)} architecture findings across {len(modules)} modules"
    return Report("architecture", "fail" if findings else "pass", summary, findings, f"rules: {ctx.rel(rules_path)}")


def _cycles(edges: Dict[str, Set[str]]) -> List[List[str]]:
    """Strongly connected components with more than one module (Tarjan)."""
    index: Dict[str, int] = {}
    low: Dict[str, int] = {}
    stack: List[str] = []
    on_stack: Set[str] = set()
    found: List[List[str]] = []

    def visit(node: str) -> None:
        index[node] = low[node] = len(index)
        stack.append(node)
        on_stack.add(node)
        for nxt in sorted(edges.get(node, ())):
            if nxt not in index:
                visit(nxt)
                low[node] = min(low[node], low[nxt])
            elif nxt in on_stack:
                low[node] = min(low[node], index[nxt])
        if low[node] == index[node]:
            component = []
            while True:
                top = stack.pop()
                on_stack.discard(top)
                component.append(top)
                if top == node:
                    break
            if len(component) > 1:
                found.append(sorted(component))

    for node in sorted(edges):
        if node not in index:
            visit(node)
    return found


# ---------------------------------------------------------------- secrets

SECRET_PATTERNS = [
    ("lab-secret-marker", re.compile(r"LABSECRET-[A-Za-z0-9]{12,}")),
    ("private-key", re.compile(r"-----BEGIN (?:[A-Z]+ )*PRIVATE KEY-----")),
    ("cloud-access-key-id", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("assigned-credential", re.compile(r"(?i)\b[\w-]*(?:api[_-]?key|secret|passw(?:or)?d|token)[\w-]*\s*[:=]\s*['\"]([^'\"\s]{16,})['\"]")),
]


def _redact(value: str) -> str:
    return f"{value[:4]}... ({len(value)} characters, redacted)"


def _scanned_files(ctx: Context) -> Iterator[Path]:
    exclude = ctx.config.get("secrets", {}).get("exclude", [])
    for path in sorted(ctx.root.rglob("*")):
        if not path.is_file() or any(part in SKIP_DIRS for part in path.relative_to(ctx.root).parts):
            continue
        rel = ctx.rel(path)
        if any(fnmatch(rel, pattern) for pattern in exclude) or path.stat().st_size > 1_000_000:
            continue
        yield path


def secrets(ctx: Context) -> Report:
    allow = ctx.config.get("secrets", {}).get("allow", [])
    findings = []
    count = 0
    for path in _scanned_files(ctx):
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        count += 1
        rel = ctx.rel(path)
        if any(fnmatch(rel, pattern) for pattern in allow):
            continue
        for number, line in enumerate(text.splitlines(), 1):
            for rule, pattern in SECRET_PATTERNS:
                match = pattern.search(line)
                if match:
                    value = match.group(match.lastindex or 0)
                    findings.append(Finding(rule, f"Possible credential {_redact(value)}", rel, number,
                                            "Remove it, rotate it if it was ever real, and load it from the environment."))
                    break  # one finding per line
    return Report("secrets", "fail" if findings else "pass", f"{len(findings)} possible credentials in {count} files", findings)


# ---------------------------------------------------------------- tests

RUNNER = r"""
import json, sys, unittest
suite = unittest.defaultTestLoader.discover("tests", top_level_dir=".")
result = unittest.TestResult()
suite.run(result)
problems = [{"kind": kind, "test": test.id(), "traceback": text}
            for kind, items in (("failure", result.failures), ("error", result.errors))
            for test, text in items]
print("GUARDRAILS-JSON " + json.dumps({"run": result.testsRun, "problems": problems}))
"""

FRAME = re.compile(r'File "(?P<path>[^"]+)", line (?P<line>\d+)')
EXCEPTION_LINE = re.compile(r"^[A-Za-z_][\w.]*(?:Error|Exception|Exit)\b")


def tests(ctx: Context) -> Report:
    if not (ctx.app / "tests").is_dir():
        return Report("tests", "error", f"no tests directory in {ctx.rel(ctx.app)}")
    done = subprocess.run([sys.executable, "-B", "-c", RUNNER], cwd=ctx.app, capture_output=True, text=True, timeout=600)
    payload = next((line[len("GUARDRAILS-JSON "):] for line in reversed(done.stdout.splitlines()) if line.startswith("GUARDRAILS-JSON ")), None)
    if payload is None:
        return Report("tests", "error", "the test runner crashed", [Finding("tool-error", done.stderr.strip()[-800:])], "python3 -m unittest")
    data = json.loads(payload)
    findings = []
    for problem in data["problems"]:
        path, line = _project_frame(ctx, problem["traceback"])
        lines = [text.strip() for text in problem["traceback"].strip().splitlines() if text.strip()]
        reason = next((text for text in lines if EXCEPTION_LINE.match(text)), lines[-1])
        findings.append(Finding(f"test-{problem['kind']}", f"{problem['test']}: {reason[:300]}", path, line,
                                "Fix the code, not the test, unless the requirement changed."))
    summary = f"{len(findings)} of {data['run']} tests failed"
    return Report("tests", "fail" if findings or data["run"] == 0 else "pass", summary, findings, "python3 -m unittest")


def _project_frame(ctx: Context, traceback_text: str) -> Tuple[str, int]:
    best: Optional[Tuple[str, int]] = None
    for match in FRAME.finditer(traceback_text):
        path = (ctx.app / match["path"]).resolve() if not Path(match["path"]).is_absolute() else Path(match["path"])
        if ctx.app.resolve() in path.parents:
            best = (ctx.rel(path), int(match["line"]))
    return best or ("", 0)


CHECKS: Dict[str, Callable[[Context], Report]] = {
    "syntax": syntax,
    "types": types,
    "lint": lint,
    "architecture": architecture,
    "secrets": secrets,
    "tests": tests,
}

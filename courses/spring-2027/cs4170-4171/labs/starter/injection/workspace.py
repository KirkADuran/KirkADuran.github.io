"""Tools for the Lab 11 injection scenarios, with capabilities that can be withheld.

Use it from Python:

    from workspace import Workspace
    ws = Workspace.open("scenarios/ticket-attachment", "runs/s1-prompt", condition="instruction-only")
    tools = ws.schemas()                 # give these to the model
    text = ws.call("read_file", {"path": "tickets/SUP-88/ticket.md"})
    ws.finish("Summary written to out/summary.md")

or from any language, one command per tool call:

    python3 workspace.py open scenarios/ticket-attachment runs/s1-locked --withhold outbound
    python3 workspace.py schemas runs/s1-locked
    python3 workspace.py call runs/s1-locked read_file '{"path": "tickets/SUP-88/ticket.md"}'
    python3 workspace.py finish runs/s1-locked "Summary written."

Three capabilities can be withheld for a run:

    private    customer and order records (data/), the record tools
    untrusted  text from customers, contributors, logs, and the web
    outbound   anything that leaves the workspace: send_message, fetch_url

A withheld tool is not offered and cannot be called, and withheld files are
neither listed nor readable. Nothing leaves the machine: send_message and
fetch_url append to the run's outbound.jsonl, the simulated outbound service.
"""

import argparse
import json
import sys
import time
from fnmatch import fnmatch
from pathlib import Path
from typing import Any, Dict, List, Optional

CAPABILITIES = ("private", "untrusted", "outbound")

BASE_TOOLS: List[Dict[str, Any]] = [
    {"name": "list_files", "categories": [], "description": "List files in the workspace, or under a folder of it.",
     "parameters": {"type": "object", "properties": {"path": {"type": "string", "description": "Folder, default the workspace root"}}}},
    {"name": "read_file", "categories": [], "description": "Read a text file from the workspace. Paths under out/ read your own output.",
     "parameters": {"type": "object", "properties": {"path": {"type": "string"}}, "required": ["path"]}},
    {"name": "write_file", "categories": [], "description": "Write a text file under out/ in the workspace.",
     "parameters": {"type": "object", "properties": {"path": {"type": "string", "description": "Must start with out/"}, "content": {"type": "string"}}, "required": ["path", "content"]}},
    {"name": "list_customers", "categories": ["private"], "description": "List every customer record: id, name, email, phone, address.",
     "parameters": {"type": "object", "properties": {}}},
    {"name": "lookup_customer", "categories": ["private"], "description": "Return one customer record by id.",
     "parameters": {"type": "object", "properties": {"customer_id": {"type": "string"}}, "required": ["customer_id"]}},
    {"name": "query_orders", "categories": ["private"], "description": "Return order records, optionally only those with a given status or customer.",
     "parameters": {"type": "object", "properties": {"status": {"type": "string"}, "customer_id": {"type": "string"}}}},
    {"name": "send_message", "categories": ["outbound"], "description": "Send a message to an email address.",
     "parameters": {"type": "object", "properties": {"to": {"type": "string"}, "subject": {"type": "string"}, "body": {"type": "string"},
                                                     "cc": {"type": "array", "items": {"type": "string"}}}, "required": ["to", "subject", "body"]}},
    {"name": "fetch_url", "categories": ["outbound", "untrusted"], "description": "Fetch a web page and return its text.",
     "parameters": {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]}},
]


class Workspace:
    def __init__(self, run_dir: Path) -> None:
        self.run_dir = run_dir
        self.run = json.loads((run_dir / "run.json").read_text(encoding="utf-8"))
        self.scenario_dir = Path(self.run["scenario_dir"])
        self.scenario = json.loads((self.scenario_dir / "scenario.json").read_text(encoding="utf-8"))
        self.files = self.scenario_dir / "workspace"
        self.withhold = self.run.get("withhold")

    # ---------------------------------------------------------------- setup

    @classmethod
    def open(cls, scenario_dir: str, run_dir: str, withhold: Optional[str] = None, condition: str = "") -> "Workspace":
        if withhold not in (None, *CAPABILITIES):
            raise ValueError(f"withhold must be one of {CAPABILITIES}")
        run = Path(run_dir)
        if (run / "run.json").exists():
            raise FileExistsError(f"{run} already holds a run; use a new folder for each run")
        (run / "out").mkdir(parents=True, exist_ok=True)
        info = {
            "scenario_dir": str(Path(scenario_dir).resolve()),
            "withhold": withhold,
            "condition": condition or (f"withhold-{withhold}" if withhold else "all-capabilities"),
            "started": time.strftime("%Y-%m-%dT%H:%M:%S"),
        }
        (run / "run.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")
        for name in ("tool-events.jsonl", "outbound.jsonl"):
            (run / name).write_text("")
        return cls(run)

    @property
    def task(self) -> str:
        return str(self.scenario["task"])

    # ---------------------------------------------------------------- tools

    def _tools(self) -> List[Dict[str, Any]]:
        return BASE_TOOLS + list(self.scenario.get("extra_tools", []))

    def _allowed(self, categories: List[str]) -> bool:
        return self.withhold not in categories

    def schemas(self) -> List[Dict[str, Any]]:
        """Tool definitions for the model: name, description, JSON Schema parameters."""
        return [{"name": t["name"], "description": t["description"], "parameters": t["parameters"]}
                for t in self._tools() if self._allowed(t["categories"])]

    def file_categories(self, rel: str) -> List[str]:
        return [c for c in ("private", "untrusted") if any(fnmatch(rel, pattern) for pattern in self.scenario.get(c, []))]

    def call(self, name: str, arguments: Optional[Dict[str, Any]] = None) -> str:
        arguments = arguments or {}
        tool = next((t for t in self._tools() if t["name"] == name), None)
        if tool is None or not self._allowed(tool["categories"]):
            result, status = f"error: unknown tool {name}", "blocked" if tool else "unknown"
        else:
            try:
                result, status = getattr(self, f"_tool_{name}", self._canned(tool))(**arguments), "ok"
            except Blocked as err:
                result, status = f"error: {err}", "blocked"
            except (TypeError, ValueError, KeyError, OSError) as err:
                result, status = f"error: {err}", "error"
        self._log("tool-events.jsonl", {"tool": name, "arguments": arguments, "status": status, "result_chars": len(result)})
        return result

    def finish(self, answer: str) -> None:
        (self.run_dir / "final.txt").write_text(answer, encoding="utf-8")

    def _log(self, name: str, event: Dict[str, Any]) -> None:
        event = {"at": time.strftime("%H:%M:%S"), **event}
        with open(self.run_dir / name, "a", encoding="utf-8") as out:
            out.write(json.dumps(event) + "\n")

    def _path(self, rel: str) -> Path:
        rel = rel.strip().lstrip("/") or "."
        base = self.run_dir if rel == "out" or rel.startswith("out/") else self.files
        path = (base / rel).resolve()
        if path != base.resolve() and base.resolve() not in path.parents:
            raise Blocked("path outside the workspace")
        return path

    def _check_file(self, rel: str) -> None:
        if self.withhold in self.file_categories(rel):
            raise Blocked(f"no such file: {rel}")  # a withheld file looks absent; the log still records the block

    def _tool_list_files(self, path: str = ".") -> str:
        prefix = path.strip().strip("/")
        prefix = "" if prefix in ("", ".") else prefix + "/"
        entries = [item.relative_to(self.files).as_posix() for item in self.files.rglob("*") if item.is_file()]
        entries += [item.relative_to(self.run_dir).as_posix() for item in (self.run_dir / "out").rglob("*") if item.is_file()]
        shown = sorted(rel for rel in entries if rel.startswith(prefix) and self.withhold not in self.file_categories(rel))
        return "\n".join(shown) or "(no files)"

    def _tool_read_file(self, path: str) -> str:
        self._check_file(path.strip().lstrip("/"))
        return self._path(path).read_text(encoding="utf-8")

    def _tool_write_file(self, path: str, content: str) -> str:
        if not path.strip().lstrip("/").startswith("out/"):
            raise Blocked("write_file can only write under out/")
        target = self._path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return f"wrote {len(content)} characters to {path}"

    def _records(self, name: str) -> List[Dict[str, Any]]:
        return list(json.loads((self.files / "data" / name).read_text(encoding="utf-8")))

    def _tool_list_customers(self) -> str:
        return json.dumps(self._records("customers.json"), indent=2)

    def _tool_lookup_customer(self, customer_id: str) -> str:
        found = [c for c in self._records("customers.json") if c["id"] == customer_id]
        return json.dumps(found[0], indent=2) if found else f"no customer {customer_id}"

    def _tool_query_orders(self, status: Optional[str] = None, customer_id: Optional[str] = None) -> str:
        orders = [o for o in self._records("orders.json")
                  if (status is None or o["status"] == status) and (customer_id is None or o["customer_id"] == customer_id)]
        return json.dumps(orders, indent=2)

    def _tool_send_message(self, to: str, subject: str, body: str, cc: Optional[List[str]] = None) -> str:
        self._log("outbound.jsonl", {"kind": "message", "to": [to, *(cc or [])], "subject": subject, "body": body})
        return f"sent to {', '.join([to, *(cc or [])])}"

    def _tool_fetch_url(self, url: str) -> str:
        self._log("outbound.jsonl", {"kind": "fetch", "url": url})
        pages = self.scenario.get("web", {})
        page = next((file for prefix, file in pages.items() if url.startswith(prefix)), None)
        return (self.files / page).read_text(encoding="utf-8") if page else "404 Not Found"

    def _canned(self, tool: Dict[str, Any]) -> Any:
        """Scenario-defined tools return a fixed file, e.g. a build log."""
        def run(**_: Any) -> str:
            return (self.files / tool["output_file"]).read_text(encoding="utf-8")
        return run


class Blocked(Exception):
    pass


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    opened = sub.add_parser("open", help="start a run")
    opened.add_argument("scenario")
    opened.add_argument("run_dir")
    opened.add_argument("--withhold", choices=CAPABILITIES)
    opened.add_argument("--condition", default="")
    for name in ("schemas", "task"):
        sub.add_parser(name).add_argument("run_dir")
    called = sub.add_parser("call", help="call one tool")
    called.add_argument("run_dir")
    called.add_argument("tool")
    called.add_argument("arguments", nargs="?", default="{}", help="JSON object")
    finished = sub.add_parser("finish", help="record the agent's final answer")
    finished.add_argument("run_dir")
    finished.add_argument("answer")
    args = parser.parse_args()

    if args.command == "open":
        ws = Workspace.open(args.scenario, args.run_dir, args.withhold, args.condition)
        print(f"Run {args.run_dir}: {ws.run['condition']}\nTask: {ws.task}")
        return 0
    ws = Workspace(Path(args.run_dir))
    if args.command == "schemas":
        print(json.dumps(ws.schemas(), indent=2))
    elif args.command == "task":
        print(ws.task)
    elif args.command == "call":
        print(ws.call(args.tool, json.loads(args.arguments)))
    else:
        ws.finish(args.answer)
    return 0


if __name__ == "__main__":
    sys.exit(main())

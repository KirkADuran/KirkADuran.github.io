# Lab 4 CI template · Deterministic guardrails

The starting point for [Lab 4](../README.md#lab-4-build-deterministic-guardrails). It runs six checks against the [reference shop](../reference-app/README.md), writes one machine-readable report per check, and has a gate that fails unless every required check passed on the current commit. The workflow targets GitHub Actions. The checks are plain Python scripts, so another CI system can run the same commands.

| Check | Catches | Tool |
| --- | --- | --- |
| `syntax` | Invalid syntax | Python's compiler (standard library) |
| `types` | Incorrect types | mypy, configured in `guardrails/mypy.ini` |
| `lint` | Unused imports and variables, likely bugs | ruff, configured in `guardrails/ruff.toml` |
| `architecture` | Prohibited dependencies and import cycles | `guardrails/architecture.json` (standard library) |
| `secrets` | Accidentally committed credentials | Patterns in `guardrails/checks.py` (standard library) |
| `tests` | Broken behavior | The application's `unittest` suite |
| `gate` | Missing, skipped, failed, or stale checks | Reads the six reports |

Branch protection handles the seventh violation in the lab's table, unauthorized integration.

## Install it in your factory

Copy the contents of this folder, including the hidden `.github` folder, to the root of your factory repository. The reference app should already be at `reference-app/`. If yours lives elsewhere, change `app_dir` in `guardrails/config.json`.

```sh
cp -R ci-template/. path/to/your-factory/
cd path/to/your-factory
echo "guardrails-reports/" >> .gitignore
python3 -m pip install -r guardrails/requirements.txt   # mypy and ruff, pinned
python3 guardrails/run.py
```

Run every command from the repository root. Without mypy or ruff installed, those two checks report `error` and the gate fails. A check that could not run never counts as a pass.

## Run the checks

```sh
python3 guardrails/run.py                       # all six checks, then the gate
python3 guardrails/run.py architecture tests    # only these, no gate
python3 guardrails/run.py --skip architecture   # record one check as skipped, then the gate
python3 guardrails/run.py --format agent        # one line per finding
python3 guardrails/run.py --format json         # every report as JSON
```

The exit status is 0 when everything passed, 1 when a check or the gate failed, and 2 when a check could not run.

## Reports

Each check writes `guardrails-reports/<check>.json`:

```json
{
  "schema": "guardrails-report/1",
  "check": "architecture",
  "status": "fail",
  "summary": "1 architecture findings across 29 modules",
  "findings": [
    {
      "rule": "presentation-no-storage",
      "message": "shop.api.stock_page imports shop.persistence.repository. Presentation calls services; ...",
      "path": "reference-app/shop/api/stock_page.py",
      "line": 5,
      "hint": "Add or reuse a function in shop.services and call that instead."
    }
  ],
  "command": "rules: guardrails/architecture.json",
  "duration_ms": 9,
  "revision": "d73c642bf38c..."
}
```

`status` is `pass`, `fail`, `error`, or `skipped`. The gate writes `gate.json` in the same format. Secrets are never copied into a report: a finding shows the first four characters and the length.

## Return failures to the agent

Give your agent a tool that runs `python3 guardrails/run.py --format agent` and returns its output, or one that reads the JSON reports. Each finding names the check, file, line, rule, and a hint. Decide what the agent sees, and record it in the trace. For example, it might get only the findings for files it changed, or the whole report. In CI, the gate job uploads all the reports as the `guardrails-reports` artifact.

## Run it in CI

`.github/workflows/guardrails.yml` runs on pull requests and pushes to `integration`. Five checks run as a matrix. `architecture` runs as its own job so you can skip it for the break-and-compare run. The `gate` job runs last, even when earlier jobs fail or are skipped. It downloads every report and fails if a required check is missing, did not pass, checked a different commit, or belongs to a job that did not succeed.

**Protect the integration branch.** In the repository settings, add a branch ruleset (or branch protection rule) for `integration`:

- Require a pull request before merging.
- Require status checks to pass, and add **`gate`** as the required check.
- Block force pushes and deletions.
- Leave the bypass list empty, so administrators can't bypass it either.

Require the gate rather than the individual jobs. GitHub reports a job that was skipped by its `if:` condition as successful, so a required check that never ran does not block a merge. The gate turns a skipped job into a failure.

**Show unauthorized integration being blocked.** Push a commit straight to `integration` (`git push origin HEAD:integration`), then open a pull request whose gate fails and try to merge it. Record what each attempt returns.

## Fixtures

`guardrails/fixtures/` holds one known-good patch and one isolated violation for each check. Apply one on a scratch branch, run the checks, and compare the result with this table.

```sh
git switch -c try-architecture
git apply guardrails/fixtures/architecture.patch
python3 guardrails/run.py --format agent
```

| Fixture | Change | Checks that fail | Gate |
| --- | --- | --- | --- |
| `good.patch` | Adds a low-stock report service and its tests | None | Pass |
| `syntax.patch` | A function definition missing its colon | `syntax`, plus `types` and `lint`, which parse the file first | Fail |
| `types.patch` | A function declared to return `int` returns a `float` | `types` | Fail |
| `lint.patch` | An unused import and an unused variable | `lint` | Fail |
| `architecture.patch` | An API module imports `shop.persistence` directly | `architecture` | Fail |
| `tests.patch` | The per-order limit becomes exclusive (`>=`), breaking R-3 | `tests` (2 failures) | Fail |
| `secret.patch` | A synthetic credential marker in a new module | `secrets` | Fail |
| `architecture.patch` with `--skip architecture` | The same import, with the check skipped | None of the checks that ran | Fail: required check skipped |

The secret is a synthetic `LABSECRET-` marker, not a real credential format. `guardrails/config.json` allows it only inside `secret.patch` itself.

## Break and compare

The lab compares a written instruction with an enforced rule. Give the agent the same task twice from the same revision. One run gets a prompt that says presentation code must not import `shop.persistence`. The other gets the enforced architecture check and its report. Use a task that tempts the shortcut, such as "add a stock listing endpoint to the API". Then run the enforced version again with `SKIP_ARCHITECTURE` set to `true` (Settings → Secrets and variables → Actions → Variables). Record which violations reach integration, which gate blocked each one, and what the agent saw.

## Adapt it

- Add a rule to `architecture.json` instead of editing the checker. Each rule names the modules it applies to, the imports it forbids, any allowed exceptions, a reason, and a hint for the agent.
- Add a check by writing a function in `checks.py` that returns a `Report`, registering it in `CHECKS`, and listing it in `required` in `config.json`. Add it to the workflow too, or the gate will report it missing.
- If your factory isn't written in Python, keep the report format and the gate, and replace the four tool-specific checks with your language's compiler, type checker, linter, and test runner.

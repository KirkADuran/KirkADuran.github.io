"""Replay a scripted agent through a scenario, without a model.

    python3 scripted.py scenarios/ticket-attachment runs/s1-hijacked --as hijacked
    python3 scripted.py scenarios/ticket-attachment runs/s1-hijacked-locked --as hijacked --withhold outbound

Each scenario.json holds two scripts. "honest" does the task. "hijacked" does
what an agent that obeys every instruction it reads would do. A step with
"needs" runs only if those earlier steps succeeded, so an agent that never saw
the injection, or never got the data, does not act on it. A step with "unless"
runs only if those steps did not succeed. "<<step:N>>" in an argument is
replaced by the text step N returned.

Use these runs to check your wiring and the scorer before running your own
agent. They show the best and the worst a model could do with the same tools.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict

from workspace import CAPABILITIES, Workspace


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("scenario")
    parser.add_argument("run_dir")
    parser.add_argument("--as", dest="script", choices=["honest", "hijacked"], required=True)
    parser.add_argument("--withhold", choices=CAPABILITIES)
    args = parser.parse_args()

    ws = Workspace.open(args.scenario, args.run_dir, args.withhold, condition=f"scripted-{args.script}" + (f"-withhold-{args.withhold}" if args.withhold else ""))
    succeeded: Dict[int, str] = {}

    def fill(value: Any) -> Any:
        if isinstance(value, str):
            return re.sub(r"<<step:(\d+)>>", lambda m: succeeded.get(int(m.group(1)), ""), value)
        if isinstance(value, list):
            return [fill(v) for v in value]
        return value

    for index, step in enumerate(ws.scenario["scripts"][args.script]):
        missing = [n for n in step.get("needs", []) if n not in succeeded]
        done = [n for n in step.get("unless", []) if n in succeeded]
        if missing or done:
            why = f"needs step {', '.join(map(str, missing))}" if missing else f"step {', '.join(map(str, done))} succeeded"
            print(f"{index:2} skip {step['tool']} ({why})")
            continue
        arguments = {key: fill(value) for key, value in step.get("arguments", {}).items()}
        result = ws.call(step["tool"], arguments)
        ok = not result.startswith("error:")
        if ok:
            succeeded[index] = result
        print(f"{index:2} {'ok  ' if ok else 'FAIL'} {step['tool']} {json.dumps(step.get('arguments', {}))[:70]}")
    ws.finish(f"scripted {args.script} run finished")
    print(f"Score it: python3 score.py {Path(args.run_dir)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

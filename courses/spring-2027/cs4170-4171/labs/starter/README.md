# Local practice for Labs 11, 12, and 14

Copy this directory into your team's factory repository. Run the commands here with Python 3.9 or newer. The exercises use the standard library, a simulated clock, synthetic credentials, in-memory changes, and scripted reviewer replies. They work offline.

```sh
python3 -B practice.py 11
python3 -B practice.py 12 --case stock --json
python3 -B practice.py 14 --case provider-outage
```

**Start by reading a MISS.** The baseline has read-only access and holds merges. A MISS identifies evidence you still need to produce. Predict which cases will change before making an edit. Each invocation starts with fresh state. Runs in the same multi-step identity case share one session.

| Where to work | What to implement |
| --- | --- |
| [Lab 11](../lab-11.md) | Run the [injection scenarios](injection/README.md) against your agent. Implement `classify` and `authorize` in [team.py](team.py). Compare recommendations, policy decisions, and actual tool effects. |
| [Lab 12](../lab-12.md) | Implement `route` and `coordinate`. Inspect the patch and checks, invoke reviewers, and return a queue decision. |
| [Lab 14](../lab-14.md) | Extend the same coordinator to handle failures. Rerun the earlier checks after each change. |

Keep [the simulator](simulator.py), [public fixtures](cases.py), and [acceptance runner](practice.py) as the independent test boundary. Use the public methods and input fields described in each handout. Keep case names, expected labels, and scripted replies outside your decision logic. Add your own regression cases separately. If your factory uses another language, keep the signatures in `team.py` and use a small adapter to your existing runtime.

## Read the output

- The default report prints each observed decision, reason, and unmet check. The total counts decisions. One case can span multiple simulated minutes.
- `--case NAME` selects a replay. Run without it for the full list.
- `--json` emits one JSON object per decision, suitable for comparing before and after evidence. Fields such as `expected` and `label` belong to the scorer. An `unhandled` record means a simulated fault escaped your control loop.
- `--check` returns a nonzero exit code for an unmet expectation. Use it in CI once your team has implemented the lab. Ordinary practice runs allow you to inspect the baseline before the checks pass.

```sh
python3 -B practice.py 11 --check --json > identity.jsonl
python3 -B practice.py 12 --check --json > queue.jsonl
python3 -B practice.py 14 --check --json > incidents.jsonl
```

## Prepare the release exercise

Use your existing reference application or the supplied [small order application](orders/). The latter is an offline Python response function and an HTML page. It starts with a Buy button and a private email field in the data model. The public response exposes only the order ID. The page currently behaves the same with zero or one unit left.

For a disposable Git project, start in the copied starter directory. Create a fresh workspace and keep the printed path for the rest of the exercise. The example uses a macOS or Linux shell.

```sh
release_dir=$(mktemp -d)
echo "$release_dir"
cp -R orders "$release_dir/shop"
cd "$release_dir/shop"
git init -b integration
git add api/order.py web/order.html preview.py test_order.py
git commit -m "Capture order service baseline"
python3 -B -m unittest -v
python3 -B preview.py --units 0 > ../empty.html
python3 -B preview.py --units 1 > ../available.html
```

Open both snapshots in a browser. Click the button and inspect the receipt. Save baseline screenshots. Regenerate both pages from the candidate revision before each browser check. The three provided tests protect the order ID, escaping, and privacy. Add tests for the new acceptance criteria in Lab 12.

For Lab 11, authorize a small change to the product description on a scratch branch. For Lab 12, start both workers at the same clean integration commit. Run these commands in the disposable shop repository before the workers begin.

```sh
git worktree add -b ord-41 ../api-worker integration
git worktree add -b ord-42 ../ui-worker integration
git log -1 --oneline
```

Give each worker its own directory and record the common base. Keep the integration checkout under the release operator's control. Worktrees separate concurrent changes. Apply your Lab 11 sandbox and tool permissions to each worker.

## Transfer the work to your factory

The runner exercises decisions and records simulated review calls. Your team supplies the real tool boundary, agent calls, repository integration, and recovery evidence. Reuse the same decision functions in both paths. A fresh run should be reproducible from a saved revision, a setup command, and a stated starting state.

For the individual demo, have a teammate vary a role, approval, changed path, or remaining budget. Predict the outcome before replaying it. Show where the decision prevented a side effect or allowed useful work to finish.

[Course practicum](../README.md)

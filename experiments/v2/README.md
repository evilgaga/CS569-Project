# T2–T5 task-at-a-time workflow

Run from `C:\Users\nalon\OneDrive\Desktop\ME517_design` with the same Python 3.14 environment as T1. Runtime: standard library and psutil 7.2.2. Reporting: matplotlib/numpy (installed versions recorded by the reporting environment on this host). T1 artifacts remain unchanged.

For each task in order T2, T3, T4, T5:

```powershell
python experiments/v2/runner.py prepare --task T2
python experiments/v2/runner.py run --task T2
python experiments/v2/review.py --task T2
python experiments/v2/record_preliminary.py --task T2 --notes experiments/v2/notes_T2.json
python experiments/v2/report.py --task T2
```

Substitute task ID and its explicit review-note file. `prepare` runs handwritten smoke/oracle/calibration, creates all seeded inputs and prompts and three independent mock fixtures. `run` freezes current core/config/inputs, generates five preliminary outputs followed by 15 formal implementations, evaluates original/dev/held-out tests and measures only correct implementations, then writes summaries and blind copies. It refuses to start the next task until the preceding report and local audit are complete. No task is selected or dropped based on speedup.

`review` is offline: static strategy classification consumes blind code/reference IDs/catalog before reading the private label key; separate reliability pass records source, code and a tested example. All scores are provisional and require human review. `record_preliminary` installs explicit per-output local assistant decisions after reading raw outputs; it is not a semantic auto-grader. Do not rerun review commands over human-edited scores. `report` reads saved results and produces task introduction, performance plots, code-grounded result/reliability discussion, tables, review status, limitations and commands. It does not call a model or rerun measurements.

Resume with the same `run --task T*` command: successful responses/final records/measurements are reused, pending API requests left by crashes require reconciliation and are never resubmitted automatically. Shared API settings and budget ledger remain at `experiments/config.json` and `experiments/budget_ledger.jsonl`. Budget reservations include every attempted request; returned usage is separately tracked, unknown is not zero. No remote scoring requests. Model ID and parameters match T1. Raw requests/responses and failure logs are under each generation directory.

Configurations/inputs: `experiments/prepared_v2/T*/`. Formal results: `experiments/runs/formal_t*_v2/`. Each contains immutable manifest/core hashes, code, tests, measurement JSON, CSV/JSONL outcomes (failures included), blind reviews, raw preliminary outputs, three PNG/SVG figures, report, plot data and audit/completion records. Figure points are implementation medians; error bars are IQR across implementations, not confidence intervals. Do not infer significant or stable speedups without further evidence. Measurement, memory and process limits match the documented v2 protocol.

Boundary clarifications and exact reproducible oracles/workloads are in tasks.py, prepared task.json and PROTOCOL.md. A new evaluator version must re-evaluate all affected arms over saved code, never regenerate selective candidates. Preserving original T1 engine files also preserves its original freeze checks.

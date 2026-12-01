# Analogy-Guided Planning experiment

Workspace: `C:\Users\nalon\OneDrive\Desktop\ME517_design`.
Run commands from that directory. Python 3.14 is used on this host; the manifest records the exact build. T1 uses the original frozen engine below. T2–T5 use the separate [v2 workflow](v2/README.md), with prepared inputs under prepared_v2 and formal_t*_v2 runs; see [T2–T5 results](T2_T5_RESULTS.md) for current completion status. T6–T10 remain pending. Never treat mock or calibration files as model evidence.

```powershell
python -m pip install -r experiments/requirements.txt
python experiments/engine.py prepare
python experiments/engine.py smoke
python experiments/engine.py calibrate
python experiments/engine.py pilot --run-id pilot_valid
python experiments/engine.py run --task T1 --run-id formal_t1_v1
python experiments/engine.py preliminary --task T1 --run-id formal_t1_v1
python experiments/reports/local_review.py
python experiments/reports/build_report.py
python experiments/reports/audit.py
python experiments/engine.py summarize --task T1 --run-id formal_t1_v1
```

The first three preparatory commands must occur **before freeze**; prepare changes the environment record. Do not rerun prepare after formal generation. Existing successful API responses and final records are reused. The formal command freezes hashes on first call and refuses changed inputs/engine on resume. To resume interrupted generation or measurement, repeat `run`. To repeat summaries without API calls, use `summarize`. To only complete missing measurements, use `measure`. Measurements already present are reused; a deliberate repeat must have a new separately documented evaluation namespace, never overwrite evidence.

`config.json` controls provider/model, credential path, budget, parameters, seeds, sizes and timeouts. Credential contents are never copied into records; API authorization headers are not logged. Worker processes receive a cleaned environment and no credential. API adapter is deliberately limited to `https://api.openai.com/v1`. `budget_ledger.jsonl` conservatively reserves the maximum output and a byte-based upper bound on prompt tokens for EVERY attempt, including failed or ambiguous calls. It stops before reservations exceed $10 across this experiment directory, independent of cache discounts. This is a local guard, not the OpenAI account billing limit. `usage=null` means unknown, not zero. Actual known cost is estimated from returned usage and public list prices; this is not a bill. Do not delete the ledger to bypass a cap.

The requested GPT-6.1 is instantiated as `gpt-6.1-sol`, verified via model-list API. It is an alias, not a dated immutable snapshot: response model and fingerprint (if supplied) are saved, and provider-side drift remains a reproducibility limitation. Pilot confirmed only temperature=1 and reasoning effort low/medium/high/xhigh supported. We fix low and 1 for every condition. Completion budget includes reasoning tokens. No paid API is invoked by `prepare`, `smoke`, `calibrate`, `measure`, `summarize` or `review`.

Files:

- `evidence/`: extracted report/deck text, original dataset, selected raw task records, dataset hash and API availability.
- `PROTOCOL.md`: contract decisions, source construction, scoring and measurement semantics.
- `prepared/`: development tests, hidden evaluation tests, raw benchmark inputs, seeded draws/order, exact prompts, strategy catalog, environment.
- `calibration/`: handwritten performance probes. Not formal candidates; an initial missing-dependency evaluator failure is preserved separately.
- `runs/mock_t1/`: deterministic fixture, three conditions × one smoke trial, never pooled with formal trials.
- `runs/pilot_*`: compatibility probes and one successful paid pilot; excluded from formal data.
- `runs/formal_t1_v1/manifest.json`: frozen config, hashes, timestamp and environment.
- `runs/formal_t1_v1/C*/`: raw API request/response and retry records, initial/repaired source, original+development and held-out results, raw timing samples and memory per workload.
- `runs/formal_t1_v1/results.csv`, `results.jsonl`, `implementation_results.json`, `summary.json`: aggregate and per-implementation records, failures retained.
- `runs/formal_t1_v1/preliminary/`: five T1 preliminary analogy outputs, separate reviews. Remaining 45 outputs await later tasks.
- `runs/formal_t1_v1/review/blind/`: comment-free randomized code and blind reference IDs for novelty review. Do not show `private_key.json` to the novelty reviewer. Reliability is a separate source-visible pass. `scores.json` is editable for human review; all local static/assistant ratings remain provisional until reviewed. Preserve original provisional scores when making human corrections. Local review scripts have no networking or credential access. Re-running local_review resets provisional scores, so do not run it after human edits.

Auxiliary remote scoring (`analysis/score.py`) was blocked by automatic approval review because uploading generated code and review materials for additional scoring was not specifically authorized. No scoring requests were sent. That script is retained as an unused, frozen optional implementation; use the offline commands above. Only main/pilot/preliminary model-generation requests ran. The five T1 preliminary analogy-quality outputs were collected after formal T1 generation and measurement, without changing the frozen main sources.

API timeouts/transient errors retry up to three times, with records and bounded backoff. A pending request left by a crash is **not** repeated automatically: inspect the API account/request state and the saved request/response first, then document reconciliation before removing the pending marker. Re-running a completed command never pays for the same response again. Do not replace poor, failed or slow trials with extra generations.

Generated code runs under `python -I`, a temporary working directory, import/builtin/AST restrictions, memory monitoring and wall-clock timeout. It is not a full adversarial-code OS sandbox. Only trusted model-generated task functions should be evaluated on this machine. Correctness validation gates performance. The memory metric is total process peak working set and includes interpreter/input/expected/output; it is not isolated algorithm heap usage. See protocol for all timing rules.

Human review steps: check blind novelty against the predefined catalog and all correct C0 references; separately inspect source-specific reliability using code and a tiny trace; review the three preliminary criteria. Set human reviewer/date/decision without presenting provisional scores as accepted. Keep n=5 denominators even for failures. Results without a measured C0 baseline have blank speedup. No performance gain is required for retention.

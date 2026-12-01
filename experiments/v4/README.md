# v4: independently generated C1 sources, strict core, T1–T3

Work from `C:\Users\nalon\OneDrive\Desktop\ME517_design`. Original formal results and their source labels stay immutable; v4 provides accurate source provenance and a hash-preservation audit. The older assistant-authored sources are not retroactively described as independent model-stage outputs.

For T1, then T2, then T3:

```powershell
python experiments/v4/run.py prepare --task T1
python experiments/v4/run.py source --task T1
# Read the raw source and save the local pre-code source_review.json without rewriting it.
python experiments/v4/run.py run --task T1
# Read code and source, record explicit local decisions_T1.json and analysis_T1.json.
python experiments/v4/review.py --task T1
python experiments/v4/report.py --task T1
```

Substitute task ID. `prepare` reuses original validated tests/measurements and verifies a handwritten fixture locally. `source` is a real, independent API context, sees no previous sources/code/results, selects one computing mechanism per task and saves request/response/provenance. Only exact 45–65-word source description reaches C1 code prompts; extra source-generator mapping metadata does not. One format-only repair of the same source is allowed. No candidate selection by performance or novelty, and no assistant-authored fallback. One valid but weak source remains in the study and is flagged for human review. Five C1 code contexts share that fixed source.

`run` has five fresh C0/C1/C2 trials, same gpt-6.1-sol settings and shared $10 reservation ledger. C0 prompt unchanged, C2 original seeded source assignments unchanged. C1/C2 must implement the source core or return UNMAPPABLE without code. A source-generator call does not count as a code trial. One development-only I/O/format repair; held-out, performance and review never return to the model. Source generator never participates in code repair. No new noncomputing preliminary study or remote scoring requests. Complete each task's local evaluation, review and report before the next formal task.

v4 uses the unchanged T1 or v2 evaluator appropriate to each task. Each correct implementation attempts every frozen workload; failed/timeout measurements are saved with null times, not silently replaced. Performance baseline is fresh correct C0 median per identical workload. Correctness and resource timeout are distinct evidence: code not finishing held-out in time does not establish a wrong return value. No-code declarations have no time/memory/novelty and remain in trial denominator. Plots show only correct code with valid measurements, and do not imply mechanism success.

Core/source/input freezes reject drift. Reports/reviews are separate offline artifacts with their own hashes. Blind inventory hides condition/source labels; semantic adherence uses explicit case-by-case decisions, code/library checks and a tested example. True/false/uncertain/N/A remain separate; all provisional pending human review. Catalog-outside novelty is not algorithm invention. Old-vs-new generation/timing is cross-session; T1/T3 also change soft-source prompting to mandatory prompting, confounding source authorship with instruction strength. No stable/general performance gain or statistical significance inferred from five code samples sharing one source.

Prepared state: `experiments/v4/prepared/T*/`. Formal runs: `experiments/runs/formal_t*_v4_llmc1/`. Each contains `source_generation/`, fifteen code-trial directories, immutable manifest, JSONL/CSV outcomes, plot data and PNG/SVG charts, code/source review, report and audit/completion. Preserve all records, including poor sources, unmappable declarations and failures. Resume via the same run command; saved responses/finals/measurements are reused, unreconciled pending requests require inspection before resubmission.

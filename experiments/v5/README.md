# T4–T10 experiments, independent C1 source + mandatory core

Workspace: `C:\Users\nalon\OneDrive\Desktop\ME517_design`.

Run one task completely before the next. Commands below resume saved outputs rather than pay again:

```powershell
python experiments/v5/selftest.py
python experiments/v5/prepare_task.py --task T4
python experiments/v5/run.py source --task T4
# Inspect first valid source, save source_review.json with exact description preserved.
python experiments/v5/run.py run --task T4
# Inspect blind strategy inventory/code and source-visible mechanisms; save explicit decisions/analysis.
python experiments/v5/review.py --task T4
python experiments/v5/report.py --task T4
```

Substitute T5–T8 for the original v5 commands. Earlier completion gates formal generation. T7 contract is explicitly user-confirmed: nonempty selection on nonempty input, empty input returns 0. Public original semantics and clarifications appear in task reports. T4/T5 reuse old evaluator/inputs, preserve original C0 prompt; later tasks have new validated inputs. `prepare_task.py` removes T5's archived explicit binary-search strategy instruction also from its source-generator prompt, retaining the required function name; for new T6–T10 it fixes the per-measurement subprocess timeout at 15 seconds before any source/code call. T4/T5 keep 60 seconds. New held-out inputs have exact development-input duplicates removed before any model call. T6 small input uses 100 calls per timing batch, other batching is frozen in workloads.json. All share the same model/settings, maximum one development-only repair, separate held-out and correct-code performance. No held-out feedback to model.

T9 exposed a false policy rejection: referencing `Counter.__getitem__` is ordinary safe mapping access. v5.1 permits only this previously forbidden attribute name, equivalent to subscripting, and continues blocking other private/introspection attributes. Original v5.0 outputs/results remain immutable in `formal_t9_v5_llmc1`. All fifteen trials were reevaluated and remeasured without API generation in `formal_t9_v5_1_llmc1`. The earliest saved output passing corrected development tests is selected; C2_4 therefore uses its original Counter code. The unnecessary old repair remains recorded but unused. This is an evaluator correction, not a new independent generation sample. T4–T8 had no candidate using the affected method and remain unchanged. T10 uses v5.1 from preparation onward.

```powershell
# Resume the complete corrected T9 evaluation from saved requests (no generation):
python experiments/v5/evaluator_v5_1.py correct-t9
python experiments/v5/review.py --task T9
python experiments/v5/report.py --task T9
# T10 preparation/source/formal commands; existing source/responses are reused:
python experiments/v5/evaluator_v5_1.py prepare --task T10
python experiments/v5/evaluator_v5_1.py source --task T10
python experiments/v5/evaluator_v5_1.py run --task T10
python experiments/v5/review.py --task T10
python experiments/v5/report.py --task T10
python experiments/v5/overview.py
```

The report/review/overview/final-audit entry points automatically select corrected T9 primary results. Do not mix its superseded and corrected timing samples. v5 core stays hash-frozen; the separate correction entry point and policy files have their own frozen hashes. `evaluator_correction.json` records scope, original output selection, and the zero new API calls. `t9_original_evaluation_hashes.json` verifies that the superseded run remains byte-identical.

`source_generation/` stores independent source request and response. `C0_1/` etc. store initial and repair requests/responses, candidate/final code, development and held-out results, measurements, raw five timing repetitions. `summary.json`, `results.jsonl`, `results.csv` report all trial outcomes, including no code/parse failure/timeout/UNMAPPABLE. `figures/` has PNG/SVG and exact plotted values; speedup baseline is correct fresh C0 median. Reviews are all provisional pending human; JSON decisions, code excerpts and examples provide human review interface. Mechanism relation presence is separate from correct-and-mechanism reliability.

`manifest.json` freezes source stage and formal run configuration/code/input hashes. Previous formal files snapshotted in `old_formal_hashes.json`; never edited. Report/review code is outside the evaluator freeze and records analysis separately. If evaluator changes, use a new version and reevaluate all affected conditions, never selectively regenerate.

Budget adapter uses original API transport with a cumulative $10 guard. Append-only historical reservation ledger remains intact. Settled successful attempts use recorded usage at conservative configured prices; ambiguous/no-usage attempts retain their full upper reservation. New attempts reserve their full maximum before sending. Estimates are not bills. Pending markers block ambiguous resubmission; finite retries and every attempt preserved. Credentials never copied into experiment records. Subprocess guard limits wall-clock and working set, removes credential environment, and denies filesystem/network/import reflection in candidate policy. This is a controlled local evaluator, not an OS-grade hostile-code sandbox.

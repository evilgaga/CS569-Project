# v6: multiple analogy candidates and reasoned LLM selection

Workspace: `C:\Users\nalon\OneDrive\Desktop\ME517_design`.

This exploratory extension preserves every v1–v5 result. T6, T9 and T10 run sequentially. Three new labels: D3 (three direct strategies, choose one); S1 (one pre-randomized source from the paired bundle); M3 (choose among all three sources). Five independent trials per condition/task. S1 is a random-one-from-pool ablation, not an exact reproduction of the historical one-source generator. The three-candidate prompt requests diversity and may produce a different source distribution from asking for one source. Fresh D3 controls general multi-strategy planning.

Every task has five source-agent contexts, each generating three computing-domain Objects/Relations/Actions descriptions. A set is frozen before selection or code. One format-only repair, no outcome-driven replacement. The code model first commits a structured comparison and selection; a second call in that context generates exactly one implementation. This tests model selection, not externally benchmarked best-of-three implementations. Selected source/strategy cannot change during the single development-only code repair. S1/M3 must preserve selected core or declare UNMAPPABLE during selection, without fallback code.

```powershell
python experiments/v6/selftest.py
python experiments/v6/run.py prepare --task T6
python experiments/v6/run.py sources --task T6
# Pre-code source_review.json records quality/diversity/limitations, without rewriting sources.
python experiments/v6/run.py run --task T6
python experiments/v6/review.py --task T6 --inventory-only
# Explicit source-visible decisions_T6.json and analysis_T6.json follow code-only inventory.
python experiments/v6/review.py --task T6
python experiments/v6/report.py --task T6
```

Substitute T9, then T10 after the previous completion. Existing responses, selected IDs, commitment timestamps and finished measurements resume without new paid calls. Pending markers stop ambiguous resubmission. Raw source generation/format failures, selector requests/responses, unused candidates, comparisons, rankings and rejected alternatives are retained. `selection_commit.json` is created before first code API call and verified on resume. Invalid selector format is a recorded trial failure; there is no extra selector-repair budget. No held-out or performance feedback to either LLM. Public workload profiles are shared equally; actual test inputs/seeds/expected values are not supplied.

Fresh deterministic seeds in readable prepared config; original MBPP contracts/tests and existing independent oracles reused. New held-out exact development/public-test duplicates removed. Frozen sizes/batches, one warmup/five repeats, separate Windows process peak working set, 15s per process and 1024MiB. Correctness before measurements. Baseline is fresh correct D3 median per workload. Performance failures are records, not zero times; correct-code performance is conditional and reports valid counts. All library/core claims and novelty/selection fidelity are provisional pending human review.

Source preparation is additional computation for analogy methods, recorded separately; selector/code call counts and output caps match but whole-pipeline costs and input information do not. This does not isolate analogy wording from algorithmic advice. Unselected sources lack measured counterfactual code. Historical comparisons also change public profiles and seeds, so only contemporaneous D3/S1/M3 are causal candidates. Three tasks do not establish broad generalization.

Budget uses the unchanged cumulative $10 configuration with the settlement-aware transport copied into v6. No credentials in requests or results. Source and formal manifests pin core/input files; pre-existing formal-run hash snapshot checks preservation. Human review remains explicit and separate from true model output and mock fixtures.

After all three task reports, regenerate descriptive cross-task exports without model calls:

```powershell
python experiments/v6/compare.py
python experiments/v6/costs.py
python experiments/v6/overview.py
python experiments/v6/final_audit.py
```

The overview is `experiments/MULTI_ANALOGY_SELECTION_RESULTS.md`. `comparison/plot_data.json` pins input summary hashes and workload-specific ratios of group median times; these are not paired estimators or confidence intervals. `comparison/selection_records.jsonl` retains every compared candidate and selection rationale. `comparison/human_review.csv` exposes provisional evidence plus blank reviewer/score/comment fields; regeneration preserves filled human fields. Blinded source-free code and catalog are under each run's `review/blind`; the identity key is stored separately. Costs separate shared source preparation from downstream selection/generation/repair and do not double-count source preparation.

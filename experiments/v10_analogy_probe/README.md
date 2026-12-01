# Five-task analogy-generation probe

This is a separate exploratory study of **structural validity**, not code speed or autonomous source discovery. It does not replace any v8/v9 source material.

## Design

Frozen tasks: T1/MBPP10, T4/771, T7/895, T9/187, T10/548. Five fresh generation contexts per task; one non-computing analogy per context. The prompt requires a source goal, objects/relations/actions/invariant, justified target mapping, checkable target action, transfer boundaries and a tiny example. No sample analogy or source bank is provided. Same original model and project budget; generation max 2048 tokens and independent-context review max 1536.

The five pass criteria are: non-computing source; internally coherent source; correct structural mapping; an operational target action; a correct worked example. All five must pass. A valid constructed mechanism need not have independently verified external provenance. Performance is not a pass criterion.

## Results and checking

| Task | Generated | Separate-context AI pass | Codex inspection pass | Example oracle pass |
|---|---:|---:|---:|---:|
| T1 | 5/5 | 5/5 | 5/5 | 5/5 |
| T4 | 5/5 | 5/5 | 5/5 | 5/5 |
| T7 | 5/5 | 5/5 | 5/5 | 5/5 |
| T9 | 5/5 | 5/5 | 5/5 | 5/5 |
| T10 | 5/5 | 5/5 | 5/5 | 5/5 |

**All judgments remain AI-provisional, not human approval.** Codex inspected the source assumptions, mapping arguments, target actions and boundary conditions for every output, rather than copying the grader's verdict. `codex_checks.json` records a distinct argument for each. `check_examples.py` independently computes the tiny example answers using sorting/stack and exhaustive subset or subsequence enumeration. Passing these examples is a bounded check, not a proof of every possible target input.

All 25 outputs explicitly identify their sources as **constructed thought experiments**. The separate AI reviewer labels source sufficiency strong in all 25; these raw labels and reasons are preserved. Codex leaves independent external grounding **uncertain**, because no source retrieval or primary-source verification was performed. The latter is a separate provenance assessment, not a rejection of a correct mapping. Do not report these as 25 independently documented real-world sources.

The supported result is that this model, under the explicit structured prompt, can construct structurally usable cross-domain explanations with checkable actions. It does not establish unseen-source novelty, broad domain diversity, causal code use, or runtime gains.

## Concrete examples

- **T1 trial 04:** fixed particle occupancy and energy-lowering exchanges map to replacing a selected large value by an unselected smaller value. Finite termination with no improving exchange yields the smallest-k multiset; sorting is honestly stated as an additional target obligation. Duplicate occurrences remain distinct.
- **T4 trial 02:** only the exposed layer can be peeled, and treatment must match its material. This gives latest-unfinished-first type checking and rejects `([)]`.
- **T7 corrected trial 01:** neighboring sampling stations conflict; selected/omitted endpoint states preserve nonempty plans. Impossible is not encoded as zero, so `[-4,-2,-2]` correctly returns `-2`.
- **T9 trial 02:** noncrossing equal-label threads between sediment layers preserve order and single use. `X='aab',Y='aba',m=3,n=2` gives 2; the truncated Y prefix matters.
- **T10 trial 02:** a shorter mast dominates a taller equal-capacity rig for every strict future ceiling. This maps to minimum endpoint per subsequence length; equal values replace, not extend. Chronology and frontier placement are separate target deductions.

## T7 input-error amendment

The legacy Python task library still contains `PENDING_T7_USER_CONTRACT`; the approved nonempty-selection contract is stored in `experiments/v5/inputs/T7/task.json`. Checking caught this discrepancy. All five original T7 outputs and their costs remain under `runs/T7/`, marked **setup-invalid, excluded from the 25-output analysis**. All five are uniformly repeated under the approved contract in `runs/T7_contract_corrected/`, using the same generation and review criteria. `t7_contract_amendment.json` freezes the corrected prompt and documents the affected scope. This is input-error correction, not resampling by analogy quality. Other tasks are unchanged.

## Artifacts and offline commands

`PROTOCOL.md`, `manifest.json`, `config.json`, `schedule.json`, and `prompts/` document the freeze. Each run retains raw requests/responses, usage, returned model ID and parsed outputs. `results.csv`, `summary.json`, `review_packets.json`, `codex_checks.json` and `example_checks.json` retain evidence. `human_review.csv` is an editable review interface; its human fields are blank.

```bash
python experiments/v10_analogy_probe/check_examples.py
python experiments/v10_analogy_probe/report.py
```

These two commands make no model calls. Generation/review entry points are archival paid-call commands, unnecessary for reproducing the reported results. Budget includes the setup-invalid T7 round; see `../v9/budget_final.json` for final cumulative estimates.

# T2 mandatory-mechanism amendment (v3)

Original T1–T5 results are preserved. New run: `experiments/runs/formal_t2_v3_mandatory`; prepared prompts/schema/rubric/catalog: `experiments/v3/prepared`. Original T2 source assignments, task semantics, tests, benchmark input copies and evaluator are reused read-only. Same gpt-6.1-sol parameters and shared $10 budget ledger. C0 prompt is byte-identical to v2 and five contemporaneous controls are regenerated. C1/C2 both use the same new mandatory core-mechanism + JSON status instruction. See PROTOCOL.md for exact amendment and limitations.

```powershell
# Before first freeze only:
python experiments/v3/run.py prepare
python experiments/v3/selftest.py
# Real calls; resume reuses saved records:
python experiments/v3/run.py run
# Offline, after case-by-case source/code review:
python experiments/v3/review.py
python experiments/v3/report.py
```

Mapped correct code, mapped incorrect code, unmappable declarations and generation/format failures are different outcomes. UNMAPPABLE needs an explanation and no code, receives no forced retry and has no measured time or memory. MAPPED must provide metadata and code. One repair at most from development I/O or format feedback; no held-out or performance feedback; source-adherence judgments do not trigger regeneration. Raw declarations and both attempts remain saved. No additional analogy-quality generation or remote scoring calls.

The strategy inventory is classified with blind IDs against new C0 and a catalog extended before generation. New mechanism review is case-by-case, not the old v2 source-ID shortcut; examine actual code/library behavior and test a concrete filtering example. `mechanism_decisions.json` stores explicit local assistant decisions after reading all outputs. All labels remain provisional until human review. A declaration that no mapping was found does not establish mathematical impossibility.

Performance, where reported, is conditional on correct generated code and uses the fresh v3 C0 baseline. Correct-but-noncompliant code must be labeled separately from strict successes. Never assign zero runtime to an unmappable declaration. Old-vs-new generation is a cross-session prompt-amendment comparison, not a paired timing experiment or proof of general effects. All old formal-file hashes are audited against the snapshot. API pending/reconciliation, finite retries, failure retention and sandbox precautions are unchanged from v2.

# Publication verification

Verified on the original Windows host, 2026-12-01 (Python 3.14.0). No new model calls were made.

- `python reproduce.py --mode recorded`: rebuilt historical counts 50/50, 50/50, 45/50; rebuilt final T9/T10 contrasts from 4,000 raw timing samples and checked against archived summaries.
- `python reproduce.py --mode tests --scope final`: 50/50 candidate implementations passed; zero deviations from archived correctness.
- `python reproduce.py --mode tests --scope historical`: 145/150 passed; zero deviations from archived correctness. Missing code and historical failures remain represented.
- `python reproduce.py --mode figures`: generated figures and evidence manifest successfully from recorded results.
- `python reproduce.py --mode benchmark --task T9 --limit 1`: correctness, timing and Windows peak-working-set entry points completed for one candidate. This was only an entry-point smoke test, not a new scientific measurement campaign.

Fresh local outputs are deliberately separate from the archived experimental evidence. Repeat timing values depend on hardware and background load. Human material/mechanism review fields remain provisional where indicated in the original records.

## December 1 supplement

- `experiments/v9/audit.json`: all 30 frozen T9 candidates and all 45 new candidates pass; 990 + 1,440 measurement inputs and 12,150 raw timing samples verified, no measurement failures. Source hashes, five samples per input, medians, and pre-test commits checked.
- 15,686 previously published experiment files are byte-identical; the prior shared budget ledger is an exact prefix of the new append-only ledger.
- `python experiments/v9/reproduce.py --stage extension` and `--stage new`: all 30/45 candidates reaggregate to ten complete workload cells without API calls.
- `python experiments/v9/reproduce.py --stage new --benchmark --limit 1`: new isolated correctness/timing/peak-memory smoke test succeeds, with the archived mixed order filtered to the selected candidate, saved outside experiments. It does not replace original scientific timings.
- `python experiments/v10_analogy_probe/check_examples.py`: 25/25 worked-example answers pass independent computational oracles. Separate AI review and Codex inspection each provisionally pass structural validity 25/25; human fields remain blank and external source provenance is unverified.
- Current PDF compiled with resolved references and no overfull boxes; all nine pages and both new figures visually inspected. Original report/source retained separately.
- Known lifetime cost estimate $6.610554, conservative exposure $6.701784, under the unchanged $10 ceiling; includes the setup-invalid T7 round. These are estimates, not provider bills.

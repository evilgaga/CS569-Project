# Publication verification

Verified on the original Windows host, 2026-12-01 (Python 3.14.0). No new model calls were made.

- `python reproduce.py --mode recorded`: rebuilt historical counts 50/50, 50/50, 45/50; rebuilt final T9/T10 contrasts from 4,000 raw timing samples and checked against archived summaries.
- `python reproduce.py --mode tests --scope final`: 50/50 candidate implementations passed; zero deviations from archived correctness.
- `python reproduce.py --mode tests --scope historical`: 145/150 passed; zero deviations from archived correctness. Missing code and historical failures remain represented.
- `python reproduce.py --mode figures`: generated figures and evidence manifest successfully from recorded results.
- `python reproduce.py --mode benchmark --task T9 --limit 1`: correctness, timing and Windows peak-working-set entry points completed for one candidate. This was only an entry-point smoke test, not a new scientific measurement campaign.

Fresh local outputs are deliberately separate from the archived experimental evidence. Repeat timing values depend on hardware and background load. Human material/mechanism review fields remain provisional where indicated in the original records.

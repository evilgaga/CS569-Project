# CS569 Project: Analogy-Guided Planning for LLM-Generated Software Components

Course artifact by Changqing Li. **Start here** to reproduce the results presented in class. This public repository includes more exploratory versions than the final presentation; the scope below identifies the reported artifacts.

## Results presented in class

### Supplement frozen on December 1, 2026

The original v8 results below are preserved. Two separate supplementary studies are documented in:

- [`experiments/v9/README.md`](experiments/v9/README.md): all 30 existing T9 candidates on expanded dense/medium/sparse/disjoint/asymmetric inputs, followed by 15 fresh D/A/M solver runs requesting exactly three implementations each. All 45 new candidates pass correctness. Figures distinguish strategy coverage, measured pool-best performance, and the model's pre-test committed choice. Five solver runs per condition remain the independent units.
- [`experiments/v10_analogy_probe/README.md`](experiments/v10_analogy_probe/README.md): five fresh analogy generations for each of T1/T4/T7/T9/T10. All 25 retained outputs provisionally pass structural checks and their tiny worked examples pass independent executable oracles. All sources self-identify as constructed thought experiments; no autonomous retrieval or independently documented source discovery is established. T7's legacy placeholder-input round is retained as setup-invalid and uniformly repeated with the approved contract.

Summary of the T9 supplement:

| T9 supplement | D | A | M |
|---|---:|---:|---:|
| Correct candidates | 15/15 | 15/15 | 15/15 |
| Mean families per run | 2.2 | 3.0 | 2.8 |
| Mean competitive families | 2.0 | 2.0 | 2.0 |
| Pool-best speedup vs paired D pool | 1.000 | 0.967 | 0.927 |
| Precommitted speedup vs paired D choice | 1.000 | 1.011 | 1.042 |

Both A and M beat the committed D choice in only 2/5 blocks. All groups cover the same three known families across their five runs. Sparse matching is useful on sparse nonzero inputs, but added coverage does not automatically improve the candidate pool or deployment selection. These are exploratory observations, not a confirmed narrative-specific benefit.

Offline supplement commands (no key or API calls):

```bash
python experiments/v9/reproduce.py --stage extension
python experiments/v9/reproduce.py --stage new
python experiments/v9/analyze.py report
python experiments/v10_analogy_probe/check_examples.py
python experiments/v10_analogy_probe/report.py
```

Fresh serial timing in a separate directory is available with `python experiments/v9/reproduce.py --stage new --benchmark --out reproduction_runs/v9_fresh`; add `--limit 1` for a smoke test. Only Windows peak working set is comparable with the archived memory measurements. `generate`, `grade`, and `review` commands initiate paid calls and are unnecessary for offline reproduction. The cumulative budget snapshot is `experiments/v9/budget_final.json`; all experiments remain under the original $10 ceiling. The previous compiled report/source are retained in `outputs/Course_Final_PreSupplement_2026-12-01/`.

### Original historical exploration and v8 pilot

1. **Ten-task historical exploration:** one designated version per MBPP task, 150 scheduled trials. Direct generation C0 and computing-domain analogy C1 each pass 50/50; random distant concept C2 passes 45/50. These are descriptive counts across documented versions, not a pooled causal effect.
2. **Final v8 pilot:** T9 longest common subsequence and T10 strictly increasing subsequence. Five independent solver runs per condition/task: D direct multi-strategy planning, A grounded analogy, M equivalent target-side mechanism hint. All 30 committed selections and all 50 candidate implementations pass. Selection is committed before testing/timing.
3. **Code and literature analysis:** strong source correspondence does not establish causal use or runtime improvement. The post-hoc candidate-pool diagnosis is separate from the precommitted primary results.

| Final task | Correct selected D / A / M | A vs D speedup | M vs D speedup | A vs M speedup |
|---|---|---:|---:|---:|
| T9 | 5/5, 5/5, 5/5 | 0.919 | 0.794 | 1.157 |
| T10 | 5/5, 5/5, 5/5 | 0.953 | 0.932 | 1.022 |

Speedup > 1 favors the numerator. These are paired geometric speedups over five blocks, with both sizes equally weighted. They are not pooled absolute runtimes. Five runs and incomplete human review limit conclusions. Equal API allowances do not mean equal actual expenditure. No stable analogy-over-direct advantage was established.

**Report:** [PDF](outputs/Course_Final_2026-12-02/Course_Project_Final_Draft.pdf) · [LaTeX](outputs/Course_Final_2026-12-02/main.tex) · [detailed literature/code analysis](outputs/Course_Final_2026-12-02/literature_analysis/ANALYSIS_ZH.md).

## Quickest reproduction: no key, no API, no new timing

```bash
git clone https://github.com/evilgaga/CS569-Project.git
cd CS569-Project
python reproduce.py
```

This standard-library-only command reads the **raw frozen** v8 generation commits, correctness records and per-input timing samples, reconstructs condition counts and paired speedups, checks them against archived summaries, and writes a verification report under `reproduction_runs/`. It also reconstructs the designated historical correctness table. Expected: 145/150 historical passing trials; 50/50 final candidates; 30/30 final selections; 800 measurement inputs including references; 4000 timing samples. It does not load credentials, import API clients, or contact a model.

## Fresh local correctness and performance evaluation

Original environment: Windows 11, CPython 3.14.0, psutil 7.2.2; exact CPU/environment is [recorded here](experiments/v8/environment.json). The portable entry point supports Python 3.11+. Use 3.14 for the closest environment match.

```bash
python -m pip install -r requirements.txt
python reproduce.py --mode tests --scope final
python reproduce.py --mode tests --scope historical
```

The first test command reexecutes all 50 v8 candidates against original MBPP, development and held-out tests in independent processes. The second reexecutes available final code from the designated 150 historical trials; missing/unmappable code is recorded, and expected historical failures remain visible. Fresh timing-dependent failures can differ on another host, so the new outputs retain both archived and fresh outcomes.

Rebenchmark only the precommitted final selections, or reproduce the full candidate/reference measurement scope:

```bash
python reproduce.py --mode benchmark --task T9
python reproduce.py --mode benchmark --task T10
python reproduce.py --mode benchmark --all-candidates --include-references
```

Benchmark rules: same frozen inputs; correctness first; one warmup; five timing repeats; five inputs per size; fixed mixed measurement order per block; input construction and result validation outside timing. `--include-references` adds the three archived handwritten strategies per task. Full scope has 800 measurement inputs. `--limit 1` is available for an entry-point smoke test. New results never overwrite `experiments/` and are not represented as the original presentation data. Machine-specific runtime values will vary.

Memory matches the original method on **Windows**: peak process working set including interpreter, input, expected output and result. On other platforms the entry explicitly records the original peak method as unsupported rather than labeling a current RSS snapshot as comparable peak memory.

## Rebuild figures, diagnostics and report

```bash
python reproduce.py --mode figures
python outputs/Course_Final_2026-12-02/literature_analysis/diagnose_existing.py
```

The first command verifies recorded results and regenerates the submission figures from stored data, without rerunning timing or calling a model. The second recreates the explicitly post-hoc selection-regret diagnosis. For the PDF, install a LaTeX distribution with IEEEtran and BibTeX, then:

```bash
python outputs/Course_Final_2026-12-02/align_template.py
python outputs/Course_Final_2026-12-02/build_pdf.py
```

The user's original editable template ZIP is included under `outputs/`; alignment preserves its framework and literature while inserting the actual completed study. PDF building is optional: the compiled report is already supplied. Temporary page renders/compiler logs are omitted from publication.

## Artifact map and exact project scope

| Location | Purpose |
|---|---|
| `reproduce.py`, `tools/replay_worker.py` | New portable **offline** replay/evaluation entry, with relative paths and task-specific output checks; uses archived corrected AST policy |
| `experiments/engine.py`, `worker.py`, `v2`–`v8` | Research implementation, prompts, model clients, task contracts/oracles, evaluators, scoring and reporting scripts |
| `experiments/evidence/` | Official MBPP source/task evidence and original tests |
| `experiments/prepared/`, `prepared_v2/`, `v5/inputs/` | Historical fixed cases, seeds, workload inputs and independent-oracle expectations |
| `experiments/v7/prepared/T9`, `T10` | Exact original/dev/held-out/benchmark inputs reused by the final pilot |
| `experiments/v8/sources.json`, `materials/` | Independent source descriptions/provenance, mapping, reviews; rejected T10 draft and admitted `T10_v2` both retained |
| `experiments/v8/schedule.json`, `config.json`, `PROTOCOL.md` | Final-pilot conditions, seeds, public profiles, parameters and budget rules |
| `experiments/v8/runs/T*/block_*/D|A|M/planning|generation/` | Original model requests/responses and parsed planning/code/selection |
| `experiments/v8/runs/T*/block_*/D|A|M/evaluation/` | Every candidate source, correctness records and raw timing/memory measurements |
| `experiments/v8/runs/T*/block_*/reference_measurements/` | Same-epoch handwritten strategy measurements |
| `experiments/v8/runs/T*/candidate_results.csv`, `summary.json` | Final-pilot result tables; review labels are provisional |
| `experiments/v8/material_human_review.csv` and per-task candidate CSVs | Editable human-review fields, not automatically marked reviewed |
| `experiments/v8/final_audit.json`, `resume_check.json`, `amendments.json` | Integrity, cached-resume and version-change evidence |
| `outputs/Course_Final_2026-12-02/` | **Current class report**, figure sources/data, template provenance, discussion and presentation outline |
| Other `experiments/runs/formal_*`, `v6`, `v7`, `v7_1` | Additional exploratory/diagnostic versions retained for transparency; **not pooled into the final v8 table** |

Designated historical versions: T1–T3 `formal_t*_v4_llmc1`; T4–T8 and T10 `formal_t*_v5_llmc1`; T9 `formal_t9_v5_1_llmc1` (corrected evaluator, original generation preserved). The report's ten-task table uses exactly these folders, not all retained runs.

## Historical paths, credentials and regeneration

Original frozen records contain the author's absolute Windows paths and historical configuration, retained for provenance and byte hashes. **Use `reproduce.py` for a clone**, rather than running archived `run.py`/`pipeline.py` files that can depend on those paths or initiate paid calls. Embedded paths are historical metadata, not required directories on your machine. No key or credential file is included. Model regeneration is unnecessary for offline reproduction; a fresh API call would be stochastic, may need a different currently available model/configuration, and would not reproduce original response bytes.

## Third-party material

MBPP comes from [Google Research](https://github.com/google-research/google-research/tree/master/mbpp). Its upstream repository license is retained in `third_party/GOOGLE_RESEARCH_LICENSE`. IEEEtran class and the supplied template retain their notices. Source cards cite their official documents/original papers. No new blanket license is asserted over third-party materials.

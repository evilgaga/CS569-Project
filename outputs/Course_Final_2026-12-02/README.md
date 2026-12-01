# Course-project submission draft

Prepared 2026-11-30 for the user's stated presentation in two days (2026-12-02).

## Files

- `Course_Project_Final_Draft.pdf`: English report aligned with the supplied template ZIP, now including the focused literature comparison and post-hoc candidate-pool diagnosis.
- `main.tex`, `references.bib`, `IEEEtran.cls`: editable report source. The supplied title, author, section framework, existing related-work structure and bibliography entries are retained; completed methods/results/limitations replace plan-only content.
- `template_original/`: exact original main.tex, bibliography and class from `outputs/Project_Plan_10Tasks_Editable_Source.zip`. The ZIP itself is unchanged.
- `template_alignment.json`: provenance and summary of retained/updated content.
- `DEFENSE_GUIDE_ZH.md`: Chinese eight-slide presentation outline, Q&A and two-day finishing checklist. This is an outline, not a finished slide deck.
- `figures/`: vector PDF/SVG and PNG figures derived from recorded v8 results.
- `historical_correctness.csv`, `figure_data.json`, `evidence_manifest.json`: exact input versions and data behind report figures/tables.
- `qa_template/`: rendered pages and extracted text for visual/citation QA.
- `literature_analysis/ANALYSIS_ZH.md`: detailed Chinese comparison of five primary papers and the current results. `selection_diagnostics.csv/json` diagnoses candidate-pool versus selection effects from existing timings; it is explicitly post-hoc and never replaces the committed selections.
- `Course_Project_PreLiterature_Draft.pdf`: preserved report before the literature-analysis update. The working bibliography updates Liu et al. to its current v3 title/URL; original supplied bibliography entries remain archived under `template_original/`.

## Rebuild without model calls

From the project root:

```powershell
python outputs/Course_Final_2026-12-02/build_figures.py
python outputs/Course_Final_2026-12-02/align_template.py
python outputs/Course_Final_2026-12-02/build_pdf.py
```

`align_template.py` deterministically combines the supplied ZIP's framework/literature with the completed-study narrative archived in `draft_before_template_alignment.tex`. It does not modify the original ZIP or experiment records. To make ordinary final wording edits, edit `main.tex` and invoke only `build_pdf.py`; rerunning alignment would regenerate `main.tex`.

PDF compilation requires local MiKTeX with the existing IEEEtran bibliography style. Depending on application sandbox permissions, MiKTeX may need access to its registry/cache outside the project. Compilation does not invoke a model or alter API configuration.

## Experiment provenance

The historical table designates v4 T1–T3; v5 T4–T8 and T10; corrected v5.1 T9. Counts are 50/50, 50/50 and 45/50 under C0/C1/C2. They are descriptive, not a pooled cross-version treatment estimate.

The final pilot reads `experiments/v8/runs/T9` and `T10`, with 5 independent runs per D/A/M condition/task. All 50 candidates and all 30 selections pass. Final-pilot records, protocol, source reviews, budget and recovery evidence remain under `experiments/v8`.

Important local records:

- `C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/PROTOCOL.md`
- `C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/sources.json`
- `C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/material_human_review.csv`
- `C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/runs/T9/candidate_results.csv`
- `C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/runs/T10/candidate_results.csv`
- `C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/final_audit.json`
- `C:/Users/nalon/OneDrive/Desktop/ME517_design/experiments/v8/resume_check.json`

The original pre-supplement submission preparation used no new model calls or timing. A separately frozen December 1 supplement adds v9 T9 measurements and the v10 five-task analogy-generation probe; both are explicitly separated from original v8. Mechanism/novelty labels remain provisional. No claim of universal ineffectiveness, exact actual-cost matching, independent human approval or completed autonomous extraction is made. No credential is included in this source package.

## December 1 supplement

The current 9-page PDF includes two new figures and a five-task analogy-generation table. Raw records and detailed Chinese analysis are in `../../experiments/v9/README.md` and `../../experiments/v10_analogy_probe/README.md`. The original report/PDF/source ZIP are preserved in `../Course_Final_PreSupplement_2026-12-01/`.

T9: all 30 frozen candidates and all 45 new candidates pass; strategy coverage D/A/M=2.2/3.0/2.8 families per run, competitive coverage=2/2/2; pool speedups A/D=0.967, M/D=0.927; committed speedups=1.011/1.042. Only two of five paired selections favor A or M. Candidate-pool best is diagnostic, never substituted for pre-test selection.

Analogy probe: 25/25 structurally effective under provisional AI inspection, with 25/25 example answers checked by independent oracles. All sources self-identify as constructed thought experiments; independent external provenance is unverified. Original T7 placeholder-input records are retained as setup-invalid and uniformly repeated with the approved contract.

Offline rebuild after cloning:
```bash
python experiments/v9/analyze.py report
python experiments/v10_analogy_probe/check_examples.py
python experiments/v10_analogy_probe/report.py
python experiments/v9/write_reports.py
python outputs/Course_Final_2026-12-02/align_template.py
python outputs/Course_Final_2026-12-02/build_pdf.py
```

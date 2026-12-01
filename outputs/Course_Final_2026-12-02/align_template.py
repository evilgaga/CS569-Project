"""Preserve user ZIP structure and literature; insert verified completed study."""
from pathlib import Path
import zipfile,re,json,hashlib
HERE=Path(__file__).resolve().parent;ZIP=HERE.parent/'Project_Plan_10Tasks_Editable_Source.zip'
draft=HERE/'draft_before_template_alignment.tex'
if not draft.exists():draft.write_bytes((HERE/'main.tex').read_bytes())
actual=draft.read_text(encoding='utf-8')
normalize=lambda s:s.replace('\r\r\n','\n').replace('\r\n','\n').replace('\r','\n')
with zipfile.ZipFile(ZIP) as z:
    template=normalize(z.read('main.tex').decode('utf-8-sig'));bib=normalize(z.read('references.bib').decode('utf-8-sig'))
    original=HERE/'template_original';original.mkdir(exist_ok=True)
    for name in ['main.tex','references.bib','IEEEtran.cls']:(original/name).write_bytes(z.read(name))
    (HERE/'IEEEtran.cls').write_bytes(z.read('IEEEtran.cls'))
abstract='''
We study whether analogy-guided planning improves correct LLM-generated code and whether supplied mechanisms appear in implementations. A ten-task MBPP exploration schedules 150 trials across direct generation, computing-domain analogy, and random distant concepts; 145 pass correctness evaluation. A focused follow-up compares direct multi-strategy planning, documented analogies, and equivalent target-side mechanism hints on common and increasing subsequence tasks. It permits retaining existing strategies and commits a final implementation before testing. All 30 selections and all 50 candidates pass, but analogy-to-direct paired geometric speedups are 0.919 and 0.953. Direct planning already identifies efficient strategies; differences often arise from fast paths and implementation constants. Source mechanisms also occur without analogy input. The results do not establish a general analogy benefit or its absence. They demonstrate the need for strong baselines, equivalent-mechanism controls, and separating observed code correspondence from causal attribution.
'''
preamble=template.split('\\begin{abstract}',1)[0]
front=template.split('\\section{Introduction}',1)[1].split('\\section{Approach}',1)[0]
front='\\section{Introduction}'+front
front=front.replace('We use one model and Python environment across all conditions.','Within each comparison we use one model and Python environment; protocol versions are reported separately.')
front=front.replace('The preliminary study asks whether the LLM can generate cross-domain analogies whose relationships fit each task.','The focused follow-up additionally asks whether grounded analogy improves performance beyond equivalent target-side mechanism guidance. A planned cross-domain-generation pre-study is not used to support the final-pilot conclusions.')
front=front.replace('Table~\\ref{tab:tasks} lists their IDs and performance measures.','Table~\\ref{tab:tasks} lists their IDs and descriptive correctness outcomes.')
# Keep supplied literature and citations, avoiding unnecessary precise counts that
# are not re-established by this course project's own experiment.
front=front.replace('SCAR tests this skill on scientific examples across 13 fields and finds that it remains challenging for LLMs','SCAR studies structural relationships in scientific analogies')
front=front.replace('In open-ended scientific tasks, generating analogies from shared relational structures increased solution diversity and novelty, with four biomedical case studies testing the resulting solutions','Recent studies examine analogy-guided reasoning, creative exploration, and scientific problem solving')
design=actual.split('\\section{Design and Experimental Evolution}',1)[1].split('\\section{Correctness, Measurement, and Scoring}',1)[0]
table=re.search(r'\\begin\{table\}\[t\].*?\\end\{table\}',design,re.S).group()
design=design.replace(table,'').replace('Table~\\ref{tab:historical}','Table~\\ref{tab:tasks}')
table=table.replace('tab:historical','tab:tasks')
measurement=actual.split('\\section{Correctness, Measurement, and Scoring}',1)[1].split('\\section{Results}',1)[0]
results=actual.split('\\section{Results}',1)[1].split('\\section{Discussion and Limitations}',1)[0].replace('\\subsection{','\\subsubsection{').replace('tab:historical','tab:tasks')
discussion=actual.split('\\section{Discussion and Limitations}',1)[1].split('\\section{Reproducibility and Conclusion}',1)[0]
comparison=HERE/'literature_analysis/discussion_replacement.tex'
if comparison.exists():discussion=comparison.read_text(encoding='utf-8')
conclusion=actual.split('\\section{Reproducibility and Conclusion}',1)[1].split('\\section*{Assistance and Artifact Note}',1)[0]
conclusion='\\noindent\\textbf{Project repository.} Code, archived requests/responses, evaluation data, results, and reproduction instructions are available at \\url{https://github.com/evilgaga/CS569-Project}. The repository README identifies the artifacts used in this course submission and provides offline replay commands that require no API key.\n\n'+conclusion
assistance='OpenAI Codex assisted with implementation, orchestration, source inspection, analysis, figures, and writing. Mechanism/novelty labels remain provisional pending human review. The earlier SCAR/extraction diagram is conceptual, not an implemented component. The artifact includes replay commands and excludes credentials.\n'
procedure='''
\\subsection{Experiment Procedure}
Complete each task before advancing. Freeze source material and its quality review, generate all condition outputs and pre-evaluation selections, evaluate correctness, measure every passing candidate on the same inputs, and finally review code and produce reports. The final pilot receives no test feedback or repairs. Original responses, rejected material versions, and failed or incomplete outcomes remain in the artifact. No new model experiment was added during submission preparation.
'''
text=preamble+'\\begin{abstract}'+abstract+'\\end{abstract}\n'+front+'\\section{Approach}\n\\label{sec:approach}\n'+design
text+='\\section{Evaluation}\n\\label{sec:evaluation}\n\\subsection{Dataset}\nWe retain official MBPP tests and fixed task contracts, supplementing them with independent-oracle development and held-out tests. Historical outcomes and final-pilot outcomes are reported separately.\n'+table+'\n\\subsection{Metrics}\n'+measurement+procedure+'\n\\subsection{Results}\n'+results
text+='\\section{Discussion and Threats to Validity}\n\\label{sec:discussion}\n'+discussion
text+='''\\section{Contributions}
The project provides a recoverable correctness-first workflow, a ten-task exploratory record, a controlled grounded-source follow-up, and code-based analysis separating mechanism correspondence from performance benefit. These are completed exploratory contributions, not a new optimization algorithm.
\\section{Reproducibility and Conclusion}
'''+conclusion+'\\section*{Assistance and Artifact Note}\n'+assistance+'\\bibliographystyle{IEEEtran}\n\\IEEEtriggeratref{15}\n\\bibliography{references}\n\\end{document}\n'
supplement=HERE/'supplementary_results.tex'
if supplement.exists():
    text=text.replace('\\section{Contributions}',supplement.read_text(encoding='utf-8')+'\n\\section{Contributions}',1)
    text=text.replace('No new model experiment was added during submission preparation.','The original v8 records remain unchanged; the separately frozen supplementary study is reported in Section~\\ref{sec:supplement}.')
    text=text.replace('A planned cross-domain-generation pre-study is not used to support the final-pilot conclusions.','A separate five-task generation probe measures structural analogy validity, independently of final-pilot performance.')
    text=text.replace('No new model experiment was added during submission preparation.','A separately frozen supplementary study was added after the original analysis.')
    text=text.replace('The known cumulative API-cost estimate is \\$5.79, or \\$5.88 including unsettled reservations, within the original cumulative \\$10 project cap','The original v8 cumulative API-cost estimate was \\$5.79, or \\$5.88 including unsettled reservations, within the original cumulative \\$10 project cap')
    text=text.replace('The known cumulative API-cost estimate is','Before supplementary experiments, the known cumulative API-cost estimate was')
    text=text.replace('We retain these results and do not extend trials in response to borderline findings.','We retain the original endpoints; the separately frozen follow-up below tests candidate coverage rather than extending the v8 sample toward a significance threshold.')
    text=text.replace('grounded structural analogies did not reliably outperform direct planning on the tested tasks.','the original grounded-source pilot did not establish a reliable advantage over direct planning; supplementary endpoints are reported separately.')
    text=text.replace('This project provides an evaluated workflow and a defensible non-positive result:','This project provides an evaluated workflow and evidence separating structural validity, candidate coverage, and deployment performance:')
    text=text.replace('These are completed exploratory contributions, not a new optimization algorithm.','The supplementary study adds workload-dependent strategy crossovers, fixed-candidate-pool diagnostics, and a five-task structural-analogy generation probe. These are completed exploratory contributions, not a new optimization algorithm.')
    extra_abstract=HERE/'supplementary_abstract.txt'
    if extra_abstract.exists():text=text.replace('\\end{abstract}',extra_abstract.read_text(encoding='utf-8')+'\\end{abstract}',1)
(HERE/'main.tex').write_text(text,encoding='utf-8')
additions=r'''
@misc{linebuffer, author={{AMD}}, title={Window2D: Line and Window Buffers}, howpublished={Vitis Tutorials: Hardware Acceleration, XD099, version 2024.2}, url={https://docs.amd.com/r/2024.2-English/Vitis-Tutorials-Vitis-Hardware-Acceleration/Window2D-Line-and-Window-Buffers}}
@misc{gin, author={{PostgreSQL Global Development Group}}, title={GIN Indexes}, howpublished={PostgreSQL 18 Documentation}, url={https://www.postgresql.org/docs/18/gin.html}}
@misc{paths, author={{PostgreSQL Global Development Group}}, title={pathnode.c: add\_path}, howpublished={Official source documentation, accessed November 27, 2026}, url={https://doxygen.postgresql.org/pathnode_8c_source.html}}
@techreport{fenwick, author={Peter Fenwick}, title={A New Data Structure for Cumulative Probability Tables}, institution={University of Auckland}, number={88}, year={1993}, month={May}, url={https://www.cs.auckland.ac.nz/~peter-f/FTPfiles/TechRep88.pdf}}
'''
for key in ['linebuffer','gin','paths','fenwick']:assert not re.search(r'@\w+\{'+key+r'\s*,',bib)
bib=bib.replace('Serendipity by Design: Evaluating the Impact of Cross-domain Mappings on Human and LLM Creativity','Assessing the Effect of Cross-Domain Mapping on Creativity in Humans and Large Language Models').replace('https://arxiv.org/abs/2603.19087}','https://arxiv.org/abs/2603.19087v3}')
(HERE/'references.bib').write_text(bib+'\n'+additions,encoding='utf-8')
(HERE/'template_alignment.json').write_text(json.dumps(dict(template_zip=str(ZIP),zip_sha256=hashlib.sha256(ZIP.read_bytes()).hexdigest(),preserved=['original title and author','IEEE class and preamble','Introduction subsection structure','Background and Motivation','Related Work structure and existing citation keys','original bibliography entries','Approach/Evaluation/Discussion/Contributions section structure'],updated=['abstract','completed experiment design','actual results and figures','limitations and measured conclusions'],added=['final source references','reproducibility and conclusion'],original_experiments_modified=False),indent=2)+'\n',encoding='utf-8')
print('Aligned with user-supplied ZIP; originals preserved.')

from pathlib import Path
import subprocess
HERE=Path(__file__).resolve().parent
commands=[['pdflatex','-interaction=nonstopmode','-halt-on-error','-jobname=Course_Project_Final_Draft','main.tex'],['bibtex','Course_Project_Final_Draft'],['pdflatex','-interaction=nonstopmode','-halt-on-error','-jobname=Course_Project_Final_Draft','main.tex'],['pdflatex','-interaction=nonstopmode','-halt-on-error','-jobname=Course_Project_Final_Draft','main.tex']]
for i,cmd in enumerate(commands):
    logfile=HERE/f'build_{i+1}.txt'
    with logfile.open('w',encoding='utf-8') as out:result=subprocess.run(cmd,cwd=HERE,stdout=out,stderr=subprocess.STDOUT)
    if result.returncode:print(logfile.read_text(encoding='utf-8',errors='replace')[-5000:]);raise SystemExit(result.returncode)
print('Template-aligned PDF compiled successfully.')

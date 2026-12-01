import json, re, sys, hashlib, urllib.request
from pathlib import Path
from pptx import Presentation
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parent
(ROOT/'evidence').mkdir(parents=True,exist_ok=True)
for name in ['outputs/Project_Plan_Report_10Tasks.pdf','outputs/Structured_Cross_Domain_Analogy_10Tasks.pptx']:
    p=ROOT.parent/name
    if p.suffix=='.pdf': text='\n'.join(x.extract_text() for x in PdfReader(p).pages)
    else: text='\n'.join(f'Slide {i+1}\n'+'\n'.join(s.text for s in x.shapes if s.has_text_frame) for i,x in enumerate(Presentation(p).slides))
    (ROOT/'evidence'/(p.stem+'.txt')).write_text(text,encoding='utf-8')
    print(name, p.exists(),len(text))
s=Path(r'D:\Study\files\560-api.txt').read_text(encoding='utf-8-sig')
print('Credential URL(s):',re.findall(r'https?://[^\s]+',s))
print('Credential nonsecret field names:',[l.split('=',1)[0].split(':',1)[0] for l in s.splitlines() if '=' in l or ': ' in l])
print('Credential key-like matches:',len(re.findall(r'sk-[\w-]+',s)))
url='https://raw.githubusercontent.com/google-research/google-research/master/mbpp/mbpp.jsonl'
b=urllib.request.urlopen(url,timeout=60).read()
(ROOT/'evidence'/'mbpp.jsonl').write_bytes(b)
ids=[10,18,13,771,492,9,895,1,187,548]
rows=[json.loads(l) for l in b.splitlines()]
selected=[next(r for r in rows if r['task_id']==i) for i in ids]
(ROOT/'evidence'/'selected_tasks.json').write_text(json.dumps(selected,indent=2),encoding='utf-8')
(ROOT/'evidence'/'dataset_provenance.json').write_text(json.dumps({'url':url,'sha256':hashlib.sha256(b).hexdigest()},indent=2))
print(json.dumps(selected,indent=2))

import json,re,urllib.request,urllib.error,datetime
from pathlib import Path
root=Path(__file__).resolve().parent
key=re.search(r'sk-[\w-]+',Path(r'D:\Study\files\560-api.txt').read_text(encoding='utf-8-sig')).group()
req=urllib.request.Request('https://api.openai.com/v1/models',headers={'Authorization':'Bearer '+key})
try:
    with urllib.request.urlopen(req,timeout=30) as r: data=json.load(r)
    models=[x for x in data.get('data',[]) if 'gpt-6.1' in x.get('id','')]
    result={'timestamp':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'ok','matching_models':models,'model_count':len(data.get('data',[]))}
except urllib.error.HTTPError as e:
    result={'status':'http_error','http_status':e.code,'body':e.read().decode()}
except Exception as e: result={'status':'network_error','error_type':type(e).__name__}
(root/'evidence'/'api_probe.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result,indent=2))

import hashlib,json,re,time,urllib.request,urllib.error
from pathlib import Path
import engine as shared
ROOT=shared.ROOT
read,save,now,config,budget_reservation=shared.read,shared.save,shared.now,shared.config,shared.budget_reservation

def exposure(records):
 total=0; settled=[]
 for r in records:
  p=ROOT/r["request_path"]; a=p.parent/("attempt_"+str(r["attempt"])+".json")
  log=read(a) if a.exists() else {};u=log.get("usage")
  if log.get("status")=="ok" and u and "prompt_tokens" in u and "completion_tokens" in u:
   cost=(u["prompt_tokens"]*2+u["completion_tokens"]*10)/1e6;total+=cost;settled.append({"request":r["request_path"],"attempt":r["attempt"],"cost_upper_estimate_usd":cost})
  else:total+=r["reserved_usd"]
 return total,settled

def api_call(folder,msgs,mock=False):
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True);c=config()
    payload={'model':c['model'],'messages':msgs,'max_completion_tokens':c['max_tokens'],'reasoning_effort':c['reasoning_effort'],'store':False,'service_tier':'default'}
    if c['temperature'] is not None:payload['temperature']=c['temperature']
    request=folder/'request.json';response=folder/'response.json';pending=folder/'pending.json'
    if request.exists() and read(request)!=payload:raise RuntimeError('request drift at '+str(folder))
    save(request,payload)
    if response.exists():return read(response)
    if pending.exists():raise RuntimeError('Unreconciled pending request; inspect before resubmission: '+str(pending))
    if mock:
        result={'kind':'mock','model':'mock-fixture','choices':[{'message':{'content':'Plan: order values and return the requested prefix.\n```python\ndef small_nnum(list1,n):\n    return sorted(list1)[:n]\n```'},'finish_reason':'stop'}],'usage':None}
        save(response,result);return result
    key=re.search(r'sk-[\w-]+',Path(c['credential_file']).read_text(encoding='utf-8-sig')).group()
    if c['base_url']!='https://api.openai.com/v1':raise RuntimeError('Unexpected credential destination')
    for attempt in range(c['api_attempts']):
        ledger=ROOT/'budget_ledger.jsonl'
        records=[json.loads(l) for l in ledger.read_text().splitlines()] if ledger.exists() else []
        reserved,settled=exposure(records)
        save(ROOT/'v5/budget_reconciliation.json',{'utc':now(),'exposure_usd':reserved,'settled':settled,'unknown_attempts_keep_full_reservation':True,'limit_usd':c['budget_usd']})
        reserve=budget_reservation(payload,c)
        if reserved+reserve>c['budget_usd']:raise RuntimeError('Budget guard: conservative lifetime reservation would exceed budget')
        stamp={'utc':now(),'request_path':str(request.relative_to(ROOT)),'attempt':attempt+1,'reserved_usd':reserve,'status':'pending','usage':None}
        # Reserve for each attempted request including ambiguous network errors; never release automatically.
        with ledger.open('a',encoding='utf-8') as f:f.write(json.dumps(stamp)+'\n')
        save(pending,stamp)
        req=urllib.request.Request(c['base_url']+'/chat/completions',data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json','X-Client-Request-Id':hashlib.sha256((str(folder)+str(attempt)).encode()).hexdigest()})
        started=time.monotonic()
        try:
            with urllib.request.urlopen(req,timeout=c['api_timeout_seconds']) as r:
                raw=r.read();request_id=r.headers.get('x-request-id')
            result=json.loads(raw)
            (folder/f'http_response_{attempt+1}.json').write_bytes(raw)
            save(response,result)
            save(folder/f'attempt_{attempt+1}.json',{'status':'ok','utc':now(),'duration_seconds':time.monotonic()-started,'request_id':request_id,'usage':result.get('usage'),'returned_model':result.get('model'),'system_fingerprint':result.get('system_fingerprint')})
            pending.unlink();return result
        except urllib.error.HTTPError as e:
            # Scrub credential in unexpected echoed error bodies.
            body=e.read().decode(errors='replace').replace(key,'[REDACTED]')
            save(folder/f'attempt_{attempt+1}.json',{'status':'http_error','http_status':e.code,'utc':now(),'body':body,'usage':None})
            pending.unlink()
            if e.code not in [408,409,429,500,502,503,504]:raise RuntimeError(f'API HTTP {e.code}; see safe error log') from None
        except (urllib.error.URLError,TimeoutError,OSError) as e:
            save(folder/f'attempt_{attempt+1}.json',{'status':'network_error','type':type(e).__name__,'utc':now(),'usage':None,'may_have_been_billed':True});pending.unlink()
        if attempt+1<c['api_attempts']:time.sleep(min(2**(attempt+1),8))
    save(response,{'error':'api_attempts_exhausted','usage':None});return read(response)

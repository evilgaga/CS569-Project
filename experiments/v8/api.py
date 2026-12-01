"""Same provider/payload and append-only project budget, thread-safe reservations."""
import hashlib,json,re,threading,time,urllib.request,urllib.error
from pathlib import Path
import workflow as w
import transport
LOCK=threading.RLock()

def api_call(folder,msgs,mock=False,max_tokens=4096):
    assert not mock,'live executor cannot manufacture mock responses'
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=True);c=dict(w.read(w.ROOT/'config.json'));c['max_tokens']=max_tokens
    payload=dict(model=c['model'],messages=msgs,max_completion_tokens=c['max_tokens'],reasoning_effort=c['reasoning_effort'],store=False,service_tier='default')
    if c['temperature'] is not None:payload['temperature']=c['temperature']
    reqpath=folder/'request.json';resp=folder/'response.json';pending=folder/'pending.json'
    if reqpath.exists():assert w.read(reqpath)==payload,'request drift'
    else:w.save(reqpath,payload)
    if resp.exists():return w.read(resp)
    if pending.exists():raise RuntimeError('Unreconciled pending request; no automatic duplicate submission: '+str(pending))
    assert c['base_url']=='https://api.openai.com/v1'
    key=re.search(r'sk-[\w-]+',Path(c['credential_file']).read_text(encoding='utf-8-sig')).group()
    for attempt in range(c['api_attempts']):
        with LOCK:
            ledger=w.ROOT/'budget_ledger.jsonl';records=[json.loads(x) for x in ledger.read_text(encoding='utf-8').splitlines()];ex,settled=transport.exposure(records);reserve=w.engine.budget_reservation(payload,c)
            if ex+reserve>c['budget_usd']:raise RuntimeError('Cumulative project budget guard; no new allowance')
            stamp=dict(utc=w.engine.now(),request_path=str(reqpath.relative_to(w.ROOT)),attempt=attempt+1,reserved_usd=reserve,status='pending',usage=None)
            with ledger.open('a',encoding='utf-8') as f:f.write(json.dumps(stamp)+'\n')
            w.save(pending,stamp);w.save(w.HERE/'live_budget.json',dict(exposure_before_request=ex,reserve_usd=reserve,limit_usd=c['budget_usd'],utc=w.engine.now(),synchronized_reservation=True))
        request=urllib.request.Request(c['base_url']+'/chat/completions',data=json.dumps(payload).encode(),headers={'Authorization':'Bearer '+key,'Content-Type':'application/json','X-Client-Request-Id':hashlib.sha256((str(folder)+str(attempt)).encode()).hexdigest()});start=time.monotonic()
        try:
            with urllib.request.urlopen(request,timeout=c['api_timeout_seconds']) as r:raw=r.read();request_id=r.headers.get('x-request-id')
            result=json.loads(raw)
            with LOCK:
                (folder/f'http_response_{attempt+1}.json').write_bytes(raw);w.save(resp,result);w.save(folder/f'attempt_{attempt+1}.json',dict(status='ok',utc=w.engine.now(),duration_seconds=time.monotonic()-start,request_id=request_id,usage=result.get('usage'),returned_model=result.get('model'),system_fingerprint=result.get('system_fingerprint')));pending.unlink()
            return result
        except urllib.error.HTTPError as e:
            body=e.read().decode(errors='replace').replace(key,'[REDACTED]')
            with LOCK:w.save(folder/f'attempt_{attempt+1}.json',dict(status='http_error',http_status=e.code,utc=w.engine.now(),body=body,usage=None));pending.unlink()
            if e.code not in [408,409,429,500,502,503,504]:raise RuntimeError('API HTTP '+str(e.code)+'; safe log retained') from None
        except (urllib.error.URLError,TimeoutError,OSError) as e:
            with LOCK:w.save(folder/f'attempt_{attempt+1}.json',dict(status='network_error',type=type(e).__name__,utc=w.engine.now(),usage=None,may_have_been_billed=True));pending.unlink()
        if attempt+1<c['api_attempts']:time.sleep(min(2**(attempt+1),8))
    with LOCK:w.save(resp,dict(error='api_attempts_exhausted',usage=None))
    return w.read(resp)

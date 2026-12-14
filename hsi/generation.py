from author import *
from compiler import build
from feedback import revise
import re
def delays(trace):
 if not trace.is_file():return 0.,[]
 wait=0.;start=None;msgs=[];t=0.
 for line in trace.read_text(errors='replace').splitlines():
  try:v=json.loads(line)
  except ValueError:continue
  t=float(v.get('trace_elapsed_seconds',t))
  if v.get('event_type')=='error':
   msg=v.get('raw_event',{}).get('message','')
   if re.search('429|reconnect|at capacity|rate limit|timed out',msg,re.I):
    if start is None:start=t
    msgs.append(dict(t=t,message=msg[:240]))
  elif start is not None and (v.get('event_type') or v.get('record_type')=='process.completed'):
   wait+=max(0,t-start);start=None
 if start is not None:wait+=max(t-start,0.)
 return wait,msgs
def generate(d,loc,sp,v1):
 if (loc/'generated.json').exists():return read(loc/'generated.json')
 if v1:assert (E/'freeze.json').exists()
 loc.mkdir(parents=True,exist_ok=True)
 prompt=sp['prompt']+'\n'+(d/FILES[2]).read_text()
 label='object_'+hashlib.sha256(prompt.encode()).hexdigest()[:12]
 if (loc/'start.json').exists():t0=read(loc/'start.json')['time']
 else:t0=time.time();write(loc/'start.json',dict(time=t0,prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(),modules=hashes(d)),True)
 for serial in range(1,2 if d.name=='H_final' else 11):
  job=loc/f'call{serial}'
  repo=job/'runtime'
  if (job/'status.json').exists():
   if read(job/'status.json')['ok']:break
   continue
  runtime(repo)
  argv=[USD_PY,'-m','usdcraft.cli','generation-codex','--direct','--model','gpt-6.2-sol','--reasoning','low','--keep-workspace','--repo-root',repo,'--label',label,'--json',prompt]
  start=time.time()
  try:
   with (job/'stdout.json').open('w') as stdout,(job/'generation.log').open('w') as err:
    code=launch(job,repo,argv,stdout=stdout,stderr=err).returncode
  finally:
   link=job/'home/.codex/auth.json'
   if link.is_symlink():link.unlink()
  elapsed=time.time()-start
  traces=list(repo.glob('data/local/generation_runs/*/.codex-run/timeline.jsonl'))
  wait,messages=delays(traces[-1]) if traces else (0.,[])
  try:native=read(job/'stdout.json')
  except ValueError:native={}
  ok=not code and native.get('status')=='generation_ready'
  write(job/'status.json',dict(ok=ok,exit=code,elapsed_s=elapsed,wait_s=wait,errors=messages),True)
  if ok:break
  print('native failure',loc,serial,code,flush=True)
  if d.name=='H_final' and not messages and not re.search("429|at capacity|rate limit|Reconnecting|timed out",(job/"generation.log").read_text(),re.I):raise RuntimeError('nontransport author failure '+str(job))
  if not messages and not re.search("429|at capacity|rate limit",(job/"generation.log").read_text(),re.I) and serial>=3:raise RuntimeError('nontransport author failure '+str(job))
  time.sleep(min(900,30*2**(serial-1)))
 else:raise RuntimeError('native retries exhausted '+str(loc))
 native=read(job/'stdout.json')
 script=Path(native['model_path']);prov=read(script.parent/'provenance.json')['runtime']
 assert prov['model_id']=='gpt-6.2-sol' and prov['reasoning_effort']=='low'
 cli=read(job/'cli_args.json')
 assert cli[cli.index('--model')+1]=='gpt-6.2-sol' and 'model_reasoning_effort="low"' in cli
 raw=Path(native['workspace_dir'])/'build/isaac/model_newton.usdc'
 target=loc/'model_newton.usdc'
 source_hash=digest(raw)
 tic=time.monotonic()
 try:notes=build(d,raw,sp,target,v1)
 except Exception as exc:
  notes=[f'Compiler failed on this SDK program: {type(exc).__name__}: {str(exc)[:500]}']
 if notes:
  write(loc/'initial_notes.json',notes)
  script,target,notes=revise(d,loc,script,sp,notes,v1)
 if notes and d.name=='H_final':write(loc/'unresolved.json',notes)
 elif notes:raise ValueError('unresolved sim-free findings: '+str(notes)[:300])
 assert source_hash==digest(raw)
 target.chmod(0o444)
 times=[read(s) for s in sorted(loc.glob('call*/status.json'))]
 wall=time.time()-t0
 extra=time.monotonic()-tic
 feedback_wait=sum(read(x)['wait_s'] for x in loc.glob('blue_*/timing.json'))
 active=sum(max(0.,v['elapsed_s']-v['wait_s']) for v in times)+max(0.,extra-feedback_wait)
 unit=read(target.parent/'unit.json')
 supports=unit.get('support')
 status='unadopted' if supports is None else ('fail' if any(max(x['heights_mm'])-min(x['heights_mm'])>.05 or x['margin_mm']<1.5 for x in supports) else ('pass' if supports else 'not_applicable'))
 r=dict(support_status=status,released=not notes and status in ('pass','not_applicable','unadopted'),unresolved_notes=notes,compiled=True,asset=str(target),sha256=digest(target),model=str(script),program_sha256=digest(script),author=prov['model_id'],reasoning=prov['reasoning_effort'],native=source_hash,wall_s=wall,active_s=active,excluded_s=max(0.,wall-active),attempts=times,checks=len(list(loc.glob('blue_*/request.json'))),sdk=COMMIT,author_output=str(job/'stdout.json'),modules=hashes(d))
 write(loc/'generated.json',r,True)
 print('generated',loc,round(wall),round(active),flush=True)
 return r

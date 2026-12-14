from base import *
from metrics import summary,compare
from agent import propose
from compiler import build,module,validate
import traceback,ast
def scope(sp,which):
 return which=='all' or (which=='external' and sp['kind'] in ('peg','socket','tray')) or which==sp['kind'] or (which=='socket' and sp['kind']=='peg') or sp.get('joint_type','').lower()=='physics'+which+'joint'
def unit(q,d,r,old,route_dir=None):
 assert all(r[k]==v for k,v in read((route_dir or q)/"routing.json")["route"].items() if k in ("module","failure","scope"))
 routing=read((route_dir or q)/'routing.json')['route']
 if r['module']==FILES[0]:
  from scoped import assemble
  assert not any(t in r['replacement'].lower() for t in ('frictionloss','jointfriction','filteredpairs','collisionenabledattr','physics:collisionenabled','physics:mass','drive:','physics:lowerlimit','physics:upperlimit','createaxis','createlocal','createbody','removeproperty'))
  if r['scope']!='revolute':assert not any(t in r['replacement'].lower() for t in ('joint_data','armature','newton:damping','mjc:damping'))
  r=dict(r,replacement=assemble(d,r))
 if r['module']==FILES[1]:
  for key in ['link_audit','section_issues','mesh_defects','envelope','support_samples']:
   if 'api.'+key+'(' in (d/FILES[1]).read_text():assert 'api.'+key+'(' in r['replacement'],'preserve '+key
 if r['module']==FILES[2]:
  assert not (d/FILES[2]).read_text().strip() or (d/FILES[2]).read_text().strip() in r['replacement'],'retain previous guidance verbatim'
  if routing['mechanism']=='relief':
   assert all(w in r['replacement'].lower() for w in ('prismatic','endpoint','support','collision','25','bore','cos','pi')),'missing sliding endpoint guidance'
 assert r['module'] in FILES
 for f in FILES:
  s=r['replacement'] if f==r['module'] else (d/f).read_text()
  validate(s)
  if (q/f).exists():assert (q/f).read_text()==s
  else:(q/f).write_text(s);(q/f).chmod(0o444)
 assert [f for f in FILES if digest(q/f)!=digest(d/f)]==[r['module']]
 for i in range(2):
  module(q,i)
  for x in ast.walk(ast.parse((q/FILES[i]).read_text())):
   if isinstance(x,ast.Attribute) and x.attr in ('GetName','GetStage','SetActive','SetHidden','SetInstanceable','SetMetadata','GetObjectAtPath','GetPrimStack','SetTimeCodesPerSecond','SetStartTimeCode','SetEndTimeCode','CreateKinematicEnabledAttr','CreateCollisionEnabledAttr','CreateGravityMagnitudeAttr','CreateLowerLimitAttr','CreateUpperLimitAttr','CreateJointEnabledAttr','CreateRigidBodyEnabledAttr'):raise ValueError('restricted API '+x.attr)
   if isinstance(x,ast.Constant) and isinstance(x.value,str) and any(t in x.value for t in ('/Asset/','/World/','/Links/','/Candidate/','/Joints/','__')):raise ValueError('path/identity')
def mode(q,c,r,sp):
 if not scope(sp,r['scope']):return 'reuse'
 if r['module']==FILES[0]:
  dry=read(R/q.name/'dry_run.json')
  row=read(R/q.name/f"dry_{dry['repairs']}/result.json")['dev' if q.parent==R else 'second'][c]
  return 'reuse' if row['unchanged'] else 'recompile'
 if r['module']==FILES[1]:
  dry=read(R/q.name/'dry_run.json')
  notes=read(R/q.name/f"dry_{dry['repairs']}/result.json")['dev' if q.parent==R else 'second']
  if notes[c]['notes']:return 'repair'
  if read(R/q.name/'routing.json')['route']['mechanism']=='integrity':return 'reuse'
  if any(row['notes'] and scope(locked_spec(DIRECTORY/(k+'.json'))[0],r['scope']) for k,row in notes.items()):return 'reuse'
 return 'fresh'
def repair_existing(q,loc,prev,sp,c):
 from feedback import revise
 dry=read(R/q.name/'dry_run.json')
 notes=read(R/q.name/f"dry_{dry['repairs']}/result.json")['dev' if q.parent==R else 'second'][c]['notes']
 p=loc/'correction';p.mkdir(exist_ok=True)
 write(p/'initial_notes.json',notes)
 tic=time.monotonic()
 script,asset,res=revise(q,p,Path(prev['model']),sp,notes,False)
 if res:raise ValueError('unresolved sim-free findings: '+str(res)[:300])
 req=[read(f) for f in p.glob('blue_*/request.json')]
 assert req and all((a['model'],a['reasoning'])==('gpt-6.2-sol','low') for a in req)
 asset.chmod(0o444)
 return dict(asset=asset,sha256=digest(asset),model=script,program_sha256=digest(script),author=req[-1]['model'],reasoning=req[-1]['reasoning'],checks=len(req),regenerated=True,wall_s=time.monotonic()-tic,source_sha256=prev['program_sha256'])
def compile_one(d,q,c,r):
 loc=q/c;loc.mkdir(exist_ok=True)
 sp=locked_spec(DIRECTORY/(c+'.json'))[0]
 prev=read(d/c/'candidate.json')
 assert digest(prev['model'])==prev['program_sha256']
 if (loc/'candidate.json').exists():return read(loc/'candidate.json')
 action=mode(q,c,r,sp)
 if action=='reuse':
  from usd_diff import lineage
  result=dict(prev,regenerated=False,reuse=lineage(d,c))
  write(loc/'reuse.json',result['reuse'],True)
 elif action=='repair':result=repair_existing(q,loc,prev,sp,c)
 elif action=='fresh':
  from generation import generate
  result=generate(q,loc/'author',sp,False)
  assert result['author']=='gpt-6.2-sol' and result['reasoning']=='low'
  result['regenerated']=True
 else:
  t=time.monotonic()
  from usd_diff import original
  script=Path(prev['model'])
  raw=original(prev)
  asset=loc/'model_newton.usdc'
  notes=build(q,raw,sp,asset,False)
  if notes:raise ValueError(str(notes)[:400])
  asset.chmod(0o444)
  result=dict(raw_usd=raw,asset=asset,sha256=digest(asset),model=script,program_sha256=digest(script),wall_s=time.monotonic()-t,regenerated=False)
 write(loc/'candidate.json',result,True)
 return result
from probes import test,ThreadPoolExecutor
from paired import decide
from usd_diff import diff
from metrics import origin
def evaluate(q,d,r,old):
 from dryrun import prepare
 r=prepare(q,d,r,old,unit)
 other=peer(q);other.mkdir(exist_ok=True,parents=True)
 for f in FILES:
  if not (other/f).exists():shutil.copyfile(q/f,other/f);(other/f).chmod(0o444)
 assert hashes(q)==hashes(other)
 def one(job):
  a,b,c=job
  v=compile_one(a,b,c,r)
  assert digest(v['asset'])==v['sha256'] and digest(v['model'])==v['program_sha256']
  action=mode(b,c,r,locked_spec(DIRECTORY/(c+'.json'))[0])
  if action in ('fresh','repair'):assert v['regenerated']
  if action=='reuse':assert v['asset']==read(a/c/'candidate.json')['asset'] and not v['regenerated']
 with ThreadPoolExecutor(4) as pool:list(pool.map(one,[(a,b,c) for c in CASES for a,b in [(d,q),(peer(d),other)]]))
 changes=[]
 for a,b in [(d,q),(peer(d),other)]:
  diffs={c:diff(a,b,c) for c in CASES}
  changed=[c for c in CASES if diffs[c]['changed']]
  for c in CASES:
   if (b/c/'reuse.json').exists():assert c not in changed
  write(b/'usd_diff.json',diffs)
  print('USD changed',b.parent.name,b.name,changed,flush=True)
  for c in CASES:
   if c not in changed:write(b/c/'cache.json',dict(parent=a.name,origin=origin(a,c).name,fingerprint=diffs[c]['after']))
  changes.append(changed)
 with ThreadPoolExecutor(6) as pool:list(pool.map(test,[(b,c,i) for i in (1,2,3) for b,cs in zip((q,other),changes) for c in cs]))
 for a,b,cs in zip((d,peer(d)),(q,other),changes):
  pairs={}
  for c in cs:
   paths=[origin(a,c),b]
   pairs[c]=[dict(index=i,**{k:dict(path=str(p.relative_to(E)),sha256=digest(p)) for k,p in zip(['before','after'],[x/c/f'k{i}/gate.json' for x in paths])}) for i in [1,2,3]]
  write(b/'pairs.json',pairs)
 return summary(q),summary(other),*changes
def attempt(q,d,k,j,n,history):
 check()
 assert hashes(d)==hashes(H)
 old=summary(d);oldB=summary(peer(d))
 if not (q/'begin.json').exists():write(q/'begin.json',dict(start=time.time()),True)
 def warm():
  from offline import motion_report
  from pxr import Usd
  tic=time.monotonic();w=[]
  for parent in (d,peer(d)):
   for c in CASES:
    if k<=2 and scope(locked_spec(DIRECTORY/(c+'.json'))[0],'revolute'):
     try:
      from envelope import envelope
      a=read(parent/c/'candidate.json')
      stage=Usd.Stage.Open(a['asset'])
      report=envelope(stage)
      w.append(dict(source=a['sha256'],samples=len(report["rows"]),**report))
     except Exception as exc:w.append(dict(error=str(exc)[:200]))
  write(q/'geometry_cache.json',dict(wall_s=time.monotonic()-tic,items=w))
 with ThreadPoolExecutor(1) as pool:
  job=pool.submit(warm)
  job.result()
  r=propose(d,q,k,j,history)
  job.result()
 print('proposal',q.name,r['target'],r['failure'],flush=True)
 decision=dict(parent=d.name,round=k,position=j,before=old,beforeB=oldB,after=None,afterB=None,accepted=False,meta={k:v for k,v in r.items() if k!='replacement'})
 try:
  after,afterB,changed,changedB=evaluate(q,d,r,old)
  if k<=2:
   from synthetic import cert
   decision["synthetic"]=cert(q,d)
  decision.update(decide(old,oldB,after,afterB,r,changed,changedB,read(q/"routing.json")["route"]["mechanism"],decision.get("synthetic")),changed=changed,changedB=changedB,after=after,afterB=afterB,unit=True)
 except (KeyboardInterrupt,SystemExit):raise
 except Exception as exc:
  traceback.print_exc()
  if isinstance(exc,(OSError,subprocess.TimeoutExpired)) or 'retries exhausted' in str(exc):raise
  if (q/'pairs.json').exists():
   from metrics import invalid
   faults=[dict(pool=p.parent.name,case=c,k=i,codes=sorted(codes)) for p in (q,peer(q)) for c in read(p/'pairs.json') for i in (1,2,3) if (codes:=invalid.intersection(x.get('code') for x in read(p/c/f'k{i}/gate.json')['issues']))]
   if not faults and not isinstance(exc,AssertionError):raise
   decision.update(unverifiable=faults)
  decision.update(reason='UNVERIFIABLE REJECT' if 'unverifiable' in decision else 'STATIC REJECT',error=(type(exc).__name__+' '+str(exc))[:350],unit=False)
 check()
 assert hashes(d)==hashes(H)
 if decision['accepted']:
  version=n+1
  code=hashlib.sha256(json.dumps(dict(parent=hashes(d),update=hashes(q),round=k,slot=j,source=r['failure']),sort_keys=True).encode()).hexdigest()
  decision.update(commit=f'v{version:02d}-{code[:10]}',commit_sha256=code)
  f=r['module']
  tmp=H/(f+'.tmp')
  shutil.copyfile(q/f,tmp);tmp.replace(H/f)
  assert hashes(q)==hashes(H)
 decision.update(active=(q if decision['accepted'] else d).name,hashes=hashes(H),elapsed_s=time.time()-read(q/'begin.json')['start'])
 write(q/'decision.json',decision,True)
 print('decision',q.name,decision.get('commit','reject'),decision.get('delta'),decision.get('errors_removed'),decision.get('error',''),flush=True)
 return decision
def negative(q,v):
 meta=v['meta']
 return dict(round=v['round'],proposal_id=q.name,target_module=meta['module'],failure_code=meta['failure'],hypothesis=meta['hypothesis'],diff_summary=dict(edit=meta['update'],changed=v.get('changed'),scope=meta['scope']),rejection_reason=v['reason']+' '+v.get('error',''),metric_delta={k:v.get(k) for k in ('delta','deltaB','A','B')})
def main():
 subprocess.run(['sha256sum','--quiet','-c','preregistered.sha256','pool.sha256'],cwd=E,check=True)
 d=R/'H0';history=[];n=0;memory=[]
 assert (d/'decision.json').exists()
 for k in range(1,5):
  for j in range(1,5):
   q=R/f'R{k}A{j}'
   if not (q/'decision.json').exists():write(E/'negative_memory.json',memory)
   v=read(q/'decision.json') if (q/'decision.json').exists() else attempt(q,d,k,j,n,history)
   assert v['parent']==d.name and read(q/'routing.json')['memory_size']==len(memory)
   d=R/v['active'];n+=int(v['accepted'])
   history.append(dict(v,route=read(q/'routing.json')['route']))
   if not v['accepted']:memory.append(negative(q,v))
   write(E/'negative_memory.json',memory)
  print('ROUND',k,d.name,n,summary(d)['counts'],summary(peer(d))['counts'],flush=True)
 from freeze import freeze
 if not (E/'freeze.json').exists():freeze(d)
if __name__=='__main__':main()

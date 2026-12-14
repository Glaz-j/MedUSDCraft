from compiler import *
import traceback
from agent import ask,schema,string
def snapshot(stage):
 return hashlib.sha256(stage.GetRootLayer().ExportToString().encode()).hexdigest()
def run_one(slot,d,c):
 path=read(d/c/'candidate.json')
 assert digest(path['asset'])==path['sha256']
 sp=normalize(locked_spec(DIRECTORY/(c+'.json'))[0])
 clean={k:v for k,v in sp.items() if k not in ('case_id','prompt','source','exp5_1_sha256')}
 spec=MappingProxyType(json.loads(json.dumps(clean)))
 api=Interface(sp);api.v1=False
 start=time.perf_counter()
 from usd_diff import original
 src=Usd.Stage.Open(str(original(path)))
 layer=src.Flatten(False);stage=Usd.Stage.Open(layer)
 sig=signature(stage)
 val=module(slot,0)(stage,spec,api)
 check_refs(stage)
 assert val is None or (isinstance(val,(int,float)) and math.isfinite(val)), 'invalid compiler return'
 assert signature(stage)==sig,'body / DOF mismatch'
 before=snapshot(stage)
 geometry_s=0.
 if sp.get('kind')=='joint' and 'api.envelope(' in (slot/FILES[1]).read_text():
  from envelope import envelope
  tic=time.perf_counter()
  envelope(stage)
  geometry_s=time.perf_counter()-tic
 notes=module(slot,1)(stage,spec,api)
 assert isinstance(notes,list) and all(isinstance(n,str) and n.strip() for n in notes)
 assert all(not re.search(r'(?i)\b(?:nan|[+-]?inf(?:inity)?)\b',x) for x in notes),'nonfinite check result'
 assert before==snapshot(stage) and clean==dict(spec)
 # Inspect authored numeric values. Unmodified SDK sentinel values are not proposal outputs.
 count=0
 for prim in stage.Traverse():
  for attr in prim.GetAuthoredAttributes():
   v=attr.Get()
   if v is None:continue
   try:a=np.asarray(v)
   except (TypeError,ValueError):continue
   if a.dtype.kind in 'fc':
    count+=1
    if not np.isfinite(a).all():
     old=src.GetAttributeAtPath(attr.GetPath())
     assert old and str(old.Get())==str(v),'nonfinite attribute '+str(attr.GetName())
 assert count and digest(path['asset'])==path['sha256']
 return dict(compiled=before,source=path['sha256'],notes=notes,links=api.links,envelope=api.envelope_result,mesh=api.mesh,support=api.support,motion=api.motion,sections=api.sections,numeric_arrays=count,geometry_s=geometry_s,elapsed_s=time.perf_counter()-start)
def run_all(slot,d,which="all"):
 from green import scope
 from concurrent.futures import ThreadPoolExecutor
 return {c:run_one(slot,d,c) if scope(locked_spec(DIRECTORY/(c+".json"))[0],which) else dict(reused=True,unchanged=True,source=read(d/c/"candidate.json")["sha256"]) for c in CASES}
def prepare(q,d,r,old,unit):
 if r['module']==FILES[2]:
  unit(q,d,r,old)
  if not (q/'guidance_check.json').exists():
   tick=time.perf_counter()
   unit(q,d,r,old)
   from boundary import boundary
   write(q/'guidance_check.json',dict(boundary=boundary(q),elapsed_s=time.perf_counter()-tick,sha256=hashes(q)),True)
  return r
 for i in range(3):
  slot=q/f'dry_{i}';slot.mkdir(exist_ok=True)
  if i:
   p=slot/'repair'
   if not (p/'result.json').exists():
    msg='Return ONLY the required tune function, never the complete apply wrapper. Correct only the syntax/API or runtime defect in this Python module. Preserve route, mechanism and all previous rules. Return only the corrected function. No new feature, names, paths or imports.\n'+(q/'agent/input.txt').read_text().split('\n{')[0]+'\n'+json.dumps(dict(proposal=r,diagnostic=outcome['error']),ensure_ascii=False)
    for trial in range(5):
     try:ask(p,msg,'medium',schema(replacement=string));break
     except (subprocess.SubprocessError,ValueError,OSError):
      if trial==4:raise
      p.rename(slot/('outage_'+str(time.time_ns())));time.sleep(20*(trial+1))
   r=dict(r,replacement=read(p/'result.json')['replacement'])
  if not (slot/'result.json').exists():
   begin=time.perf_counter();t=time.time()
   try:
    unit(slot,d,r,old,route_dir=q)
    from boundary import boundary
    edges=boundary(slot)
    mech=read(q/'routing.json')['route']['mechanism']
    if mech=='closure':assert all(x in r['replacement'] for x in ('link_audit','mesh_defects','section_issues','closed_solids','open_edges','nonmanifold_edges')),'Require link audit, mesh and section checks'
    if mech=='split':assert 'split_box(' in r['replacement'],'Need actual dual layer partition'
    if mech=='spin':assert all(v in r['replacement'] for v in ['patches(']),'Use all measured patches with rolling and torsional friction and condim'
    if mech in ('sweep','closure'):assert all(v in r['replacement'].lower() for v in ('cos','pi','chamber_profile','detail')),'include section calibration detail and polygon compensation formula'
    if mech=='sweep':assert all(v in r['replacement'] for v in ('reserve_Nm','nonfit_clearance_mm')),'inspect angular reserve and nonfit clearance'
    if mech=='sweep':assert all(x in r['replacement'] for x in ('link_audit','envelope','perturbed_mm','penetration_mm','mesh_defects','section_issues')),'Require complete joint, clearance and solid audit'
    result=run_all(slot,d,r["scope"]);second=run_all(slot,peer(d),r["scope"])
    from green import scope
    for parent,col in ((d,result),(peer(d),second)):
     for c,z in col.items():
      if z.get("reused"):continue
      if r['module']==FILES[0] or not scope(locked_spec(DIRECTORY/(c+'.json'))[0],r['scope']):
       ctrl=run_one(d,parent,c)
       z['unchanged']=z['compiled']==ctrl['compiled'] and z['notes']==ctrl['notes']
       if mech=='rotor':
        from mechanics import joint_data
        ref=Usd.Stage.Open(read(parent/c/'candidate.json')['asset'])
        if all((not row['angular']) or (row['inertia'] and row['inertia']+row['armature']>=3.2/120**2) for row in joint_data(ref)):assert z['unchanged'],'high inertia control must remain unchanged'
       if not scope(locked_spec(DIRECTORY/(c+'.json'))[0],r['scope']):assert z['unchanged'],'out-of-scope behavior changed'
    from contract import contract
    tests=contract(slot,read(q/'routing.json')['route']['mechanism']) if r['module']==FILES[1] else {}
    assert max(v["elapsed_s"] for v in [*result.values(),*second.values()] if not v.get("reused"))<=3.0,"per asset offline budget 3s"
    outcome=dict(ok=True,boundary=edges,dev=result,second=second,modules=hashes(slot),contracts=tests)
   except Exception as e:
    outcome=dict(ok=False,error=traceback.format_exc()[-1800:])
   outcome.update(start=t,end=time.time(),elapsed_s=time.perf_counter()-begin)
   write(slot/'result.json',outcome,True)
  else:outcome=read(slot/'result.json')
  print(q.name,slot.name,outcome['ok'],round(outcome['elapsed_s'],3),outcome.get('error','')[-350:],flush=True)
  if outcome['ok'] or i==2:
   if not (q/'dry_run.json').exists():write(q/'dry_run.json',dict(ok=outcome['ok'],repairs=i,sha256=[digest(q/f'dry_{j}/result.json') for j in range(i+1)]),True)
   if not outcome['ok']:raise ValueError('offline dry-run exhausted '+outcome['error'][-220:])
   unit(q,d,r,old)
   assert hashes(q)==outcome['modules']
   return r
if __name__=='__main__':print(run_all(H,R/'H0'))

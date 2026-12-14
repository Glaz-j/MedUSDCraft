from base import *
from PIL import Image,ImageDraw
from pxr import Usd,UsdPhysics
import re
MODEL='gpt-6.2-sol'
def schema(**k):return dict(type='object',properties=k,required=list(k),additionalProperties=False)
string={'type':'string'}
def many(o):return {'type':'array','items':o}
def ask(p,prompt,level,fmt,picture=False):
 p.mkdir(exist_ok=True,parents=True)
 write(p/'schema.json',fmt)
 (p/'input.txt').write_text(prompt)
 # Private home and PID namespace, no mount of workspace or previous sessions.
 cmd=['bwrap','--die-with-parent','--unshare-pid','--unshare-ipc','--ro-bind','/usr','/usr','--ro-bind','/etc','/etc','--dev','/dev','--proc','/proc','--tmpfs','/tmp']
 for n in ['bin','sbin','lib','lib64']:
  if Path('/'+n).exists():cmd+=['--ro-bind','/'+n,'/'+n]
 cmd+=['--ro-bind',str(Path.home()/'.local/opt/codex-0.177.0'),'/cli','--dir','/home/model/.codex','--ro-bind',str(Path.home()/'.codex/auth.json'),'/home/model/.codex/auth.json','--bind',str(p),'/task','--chdir','/task','--clearenv']
 for k,v in dict(PYTHONDONTWRITEBYTECODE='1',HOME='/home/model',CODEX_HOME='/home/model/.codex',PATH='/cli/bin:/usr/bin:/bin',LANG='C.UTF-8',**{k:os.environ[k] for k in ('HTTP_PROXY','HTTPS_PROXY','NO_PROXY')}).items():cmd+=['--setenv',k,v]
 cmd+=['--','/cli/bin/codex','exec','--skip-git-repo-check','--ephemeral','--ignore-user-config','--ignore-rules','--sandbox','read-only','--color','never','--json','--output-schema','/task/schema.json','-o','/task/result.json','--model',MODEL,'-c',f'model_reasoning_effort="{level}"','-c','project_doc_max_bytes=0']
 for f in ('shell_tool','apps','plugins','hooks','browser_use','computer_use','multi_agent','multi_agent_v2','workspace_dependencies','memories'):cmd+=['--disable',f]
 if picture:cmd+=['--image','/task/public.png']
 cmd+=['-']
 write(p/'request.json',dict(model=MODEL,reasoning=level,command=cmd,input=digest(p/'input.txt')))
 tick=time.monotonic();wait=0.;since=None
 with (p/'events.log').open('w') as out,subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True) as job:
  job.stdin.write(prompt);job.stdin.close()
  for line in job.stdout:
   out.write(line);out.flush()
   if re.search(r'Reconnecting|HTTP 429|at capacity|rate.limit',line,re.I):
    if since is None:since=time.monotonic()
   elif since is not None and 'error' not in line:
    wait+=time.monotonic()-since;since=None
  rc=job.wait()
 if since is not None:wait+=time.monotonic()-since
 elapsed=time.monotonic()-tick
 write(p/'cost.json',dict(wall_s=elapsed,wait_s=wait,active_s=elapsed-wait,exit=rc))
 if rc:raise subprocess.CalledProcessError(rc,cmd)
 return read(p/'result.json')
def observations(d,p,fn='public.png'):
 logs=[];sheet=Image.new('RGB',(960,len(CASES)*206),'#142130');dr=ImageDraw.Draw(sheet)
 for i,c in enumerate(CASES):
  sp=locked_spec(DIRECTORY/(c+'.json'))[0]
  from metrics import origin,detail
  loc=origin(d,c)/c/'k1'
  g=read(loc/'gate.json')
  assert g['mode']=='public'
  row=compact_public(g);row['issues']=list({v['code']:v for v in row['issues']}.values())
  row['spec']={k:v for k,v in sp.items() if k not in ('source','case_id','prompt','exp5_1_sha256','tools','instrument_aabbs_mm','instruments')}
  row['K3']=detail(d,c);row['passed']=bool(row['K3']['flags'][-1])
  for actions in row['actions'].values():
   for a in actions:
    a.pop('source_geometry',None)
    if 'worst_contacts' in a:a['worst_contacts']=a['worst_contacts'][:1]
  if sp['kind']=='joint':
   st=Usd.Stage.Open(read(d/c/'candidate.json')['asset'])
   from offline import motion_report,collision_meshes,open_visuals
   try:
    from mechanics import joint_data
    from envelope import audit,envelope
    row['links']=audit(st)
    row["inertia_data"]=joint_data(st)
    env=envelope(st)
    row['envelope']={'load':[{a:v for a,v in x.items() if a!='sweep'} for x in env.get("load",[])],'complete':env['complete'],'defects':env['defects'][:4],'peaks':[max(env['rows'],key=lambda z:z[key],default=None) for key in ('penetration_mm','perturbed_mm')]}
    from offline import loaded_gap
    row['loaded_clearance']=loaded_gap(st,read(loc/'static.json')['anchors'],next(loc.rglob('body_sweep.npz')))
    rep=motion_report(st);rows=rep['rows']
    row['offline']=dict(defects=rep['defects'][:6],complete=rep['complete'],peak=max(rows,key=lambda z:z['penetration_mm'],default=None),open_visuals=open_visuals(st),smallest_mesh=min(collision_meshes(st),key=lambda z:z['volume_mm3'],default=None))
   except Exception as err:row['offline']=str(err)[:180]
   row['joint_attributes']=[{a.GetName():str(a.Get()) for a in v.GetAuthoredAttributes()} for v in st.Traverse() if v.IsA(UsdPhysics.Joint)]
  st=Usd.Stage.Open(read(d/c/'candidate.json')['asset'])
  from pxr import UsdGeom
  row['enabled_collider_examples']=[]
  for prim in st.Traverse():
   if prim.HasAPI(UsdPhysics.CollisionAPI) and UsdPhysics.CollisionAPI(prim).GetCollisionEnabledAttr().Get():
    attrs={a.GetName():str(a.Get())[:145] for a in prim.GetAuthoredAttributes() if a.GetName().startswith(('mjc:','physx','newton:','xformOp:','size','physics:'))}
    row['enabled_collider_examples'].append([prim.GetTypeName(),attrs])
    if len(row['enabled_collider_examples'])>=3:break
  from support import support_samples
  if sp['kind']!='joint':
   row['support']=[dict(body=b['body'],spread_mm=max(b['heights_mm'])-min(b['heights_mm']),margin_mm=b['margin_mm'],offset_mm=b['offset_mm']) for b in support_samples(st)]
  logs.append(row)
  dr.text((7,206*i+1),f"Dev {i+1} / {sp['kind']} / public / "+('PASS' if g['passed'] else 'FAIL'),fill='#fff')
  for j,f in enumerate(sorted(loc.rglob('diagnostic.png'))[:4]):
   im=Image.open(f).convert('RGB');im.thumbnail((236,180));sheet.paste(im,(j*240,206*i+20))
 sheet.save(p/fn)
 return logs
def propose(d,q,k,j,history):
 from metrics import summary
 p=q/'agent'
 p.mkdir(exist_ok=True,parents=True)
 if (p/'result.json').exists() and (p/'result.json').stat().st_size:return read(p/'result.json')
 from replay import capture
 from telemetry import extract
 from concurrent.futures import ThreadPoolExecutor
 from replay import tasks,one
 with ThreadPoolExecutor(5) as pool:list(pool.map(one,[*tasks(d),*tasks(peer(d))]))
 micro={'A':extract(d),'B':extract(peer(d))}
 if not (q/'micro_physics_telemetry.json').exists():write(q/'micro_physics_telemetry.json',micro,True)
 assert micro==read(q/'micro_physics_telemetry.json')
 signals=observations(d,p)+observations(peer(d),p,'public_B.png')
 for row in signals:
  row['spec'].pop('source_tool_bounds',None)
  row['static']['worst_contacts']=row['static'].get('worst_contacts',[])[:2]
  row['physics'].pop('spatial_samples',None)
  row['physics'].pop('slices',None)
 from router import route
 public=summary(d);rule=route(public,k,j,history,summary(peer(d)))
 memory=read(E/'negative_memory.json')
 write(q/'routing.json',dict(route=rule,telemetry_sha=digest(q/"micro_physics_telemetry.json"),memory_sha=digest(E/'negative_memory.json'),memory_size=len(memory),schema_card=digest(E/'newton_usd_schema_card.md')))
 data=dict(micro_physics_telemetry=micro,round=k,slot=j,required_route=rule,negative_memory=memory,accepted=[h['meta'] for h in history if h['accepted']],current_sources={f:(d/f).read_text() for f in FILES},public=signals)
 card=(E/"newton_usd_schema_card.md").read_text()
 if k<=2:data['synthetic']=read(d/'physics/response.json')
 if k==3:data['historical_floor']=(E/'reference_floor.txt').read_text()
 prompt=card+"\n"+"""You are an HSI physics compiler agent. One atomic family rule per proposal. Obey required_route. Return replacement as ONLY one complete Python function named tune_"""+rule['scope']+"""(stage, spec, api), no decorators, imports, classes, comments about individual objects, or markdown. This single function replaces the prior function of the same name or is added to the existing module. The wrapper is fixed: after the base specification projection, socket/tray realization, before base rolling rules for revolute/tray, AFTER them for socket. Do NOT repeat apply or base rules. Dispatch is already enforced externally for the exact scope. All other functions remain identical. No case or asset names, paths, numeric fingerprints, external files, I/O, reflection or simulator code. Use only geometry, structural type, material and physical parameters. Do not alter bodies, gravity, mass, pose, limits, drive, frictionloss, filters, task interfaces or mobility. No GetName, GetStage or custom API inventions. Use math, np, Sdf, Gf, Usd, Vt, UsdGeom, UsdPhysics. Builtins abs all any bool dict enumerate float int isinstance len list max min range round set sorted str sum tuple zip map filter reversed next iter Exception ValueError TypeError. Respect existing authored attribute types.
4 rounds x 4, K3 paired in A and B, latest micro telemetry, public only. Negative memory shows rejected edits. Avoid repeating an equivalent rejected hypothesis. Input public first six A, next six B. Binary flags compile, spec, no shrink (external), stable, action, full. Any binary or subaction loss vetoes, no increase in unique errors. Settling target 0.50, inclusive tolerance 0.55 mm/s. Families need >=10% mean or median reduction of target excess or binary gain. For rotor only, synthetic 9/9 light stability with 6/6 unchanged heavy controls or >=10% RMS gain after stability also counts, requiring a real USD change in synthetic or Dev. Use latest data and objective. For tray preserve wall/base envelope, terminal cylinder speed <4 mm/s on both. For socket modify actual existing friction attributes after base settings, no duplication. api.patches(stage) returns (collider,material,area_radius,inner_radius,outer_radius), use only on eligible free supports. Use concise Chinese diagnosis, hypothesis, target, update. Never include any specific device name in source.\n"""+json.dumps(data,ensure_ascii=False)
 fmt=schema(diagnosis=string,hypothesis=string,target=string,update=string,replacement=string,**{x:{'type':'string','enum':[rule[x]]} for x in ['module','failure','scope']})
 start=time.time()
 for attempt in range(10):
  if (p/'events.log').exists():
   prev=q/('outage_'+str(time.time_ns()))
   shutil.move(p,prev);p.mkdir();shutil.copyfile(prev/'public.png',p/'public.png')
  try:
   result=ask(p,prompt,'medium',fmt,True)
   costs=[read(v) for v in q.glob('*/cost.json')]
   write(q/'agent_time.json',dict(wall_s=time.time()-start,active_s=sum(v['active_s'] for v in costs),attempts=costs))
   return result
  except (subprocess.SubprocessError,ValueError,OSError):
   if attempt==9:raise
   time.sleep(min(900,30*2**attempt))

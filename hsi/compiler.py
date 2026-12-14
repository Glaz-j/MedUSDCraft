from base import *
from spec_reader import normalize
import ast,re,math,builtins
import numpy as np
from types import MappingProxyType
from pxr import Gf,Sdf,Usd,UsdGeom,UsdPhysics,Vt
import exp52_compile as legacy
from mechanical_gate import authored
import mechanics
class Interface:
 def link_audit(self,stage):
  from envelope import audit
  self.links=audit(stage);return self.links
 def envelope(self,stage,n=25):
  from envelope import envelope
  self.envelope_result=envelope(stage,n);return self.envelope_result
 links=envelope_result=None
 def joint_data(self,stage):return mechanics.joint_data(stage)
 def patches(self,stage):
  from footprint import patches
  data=list(patches(stage))
  self.footprints=[dict(collider=str(c.GetPath()),material=str(m.GetPath()) if m else None,area_m=a,inner_m=b,outer_m=d) for c,m,a,b,d in data]
  return data
 footprints=None
 def bearing(self,stage):return list(mechanics.bearing(stage))
 def horizontal(self,stage):return mechanics.horizontal(stage)
 def split_box(self,stage,prim,share):return mechanics.split_box(stage,prim,share)
 def mesh_defects(self,stage):
  from offline import mesh_defects
  self.mesh=mesh_defects(stage)
  return self.mesh
 def support_samples(self,stage):
  from support import support_samples
  self.support=support_samples(stage)
  return self.support
 def motion_report(self,stage,n=25):
  from offline import motion_report
  self.motion=motion_report(stage,n)
  return self.motion
 def collision_meshes(self,stage):
  from offline import collision_meshes
  return collision_meshes(stage)
 def sweep(self,stage,n=25):
  from offline import sweep
  return sweep(stage,n)
 def open_visuals(self,stage):
  from offline import open_visuals
  return open_visuals(stage)
 def __init__(self,sp):
  self.faults=[]
  self.mesh=None
  self.motion=None
  self.support=None
  self.sections=None
  self.sp=sp
  self.v1=sp['kind']=='socket' or 'slots' in sp or ('mass_kg_by_role' not in sp)
 def audit(self,stage):
  if self.v1:
   assert (E/'freeze.json').exists()
   import audit
   return audit.authored(stage,self.sp)
  return authored(stage,self.sp)
 def section_issues(self,stage,spec):
  # Locked authored-only checks. No Newton or trajectory access.
  a=self.audit(stage)
  issues=[v for v in a.issues if v['code'] in ('SPEC_HACKING_VIOLATION','SPEC_CHAMFER_VIOLATION','JOINT_LIMIT_MISMATCH')]
  issues=[dict(x) for x in issues]
  t=spec.get('nominal_chamber_mm');v=a.visual.get('chamber_inner_diameter_mm')
  if t and t>0:
   gain=float(t/v) if v and v>0 and math.isfinite(v) else None
   if gain and abs(t-v)>.02 and not any(u.get('field')=='chamber_profile' for u in issues):
    issues.append(dict(code='SECTION_MARGIN',field='chamber_profile',detail='Check across-flat ID accuracy and continuity'))
   for u in issues:
    if u.get('field')=='chamber_profile':
     u['calibration']=dict(target_mm=t,measured_mm=v,scale=gain,formula='Rmesh=Rtarget/cos(pi/N)')
     u['detail']+='; '+json.dumps(u['calibration'])+'; scale inner ring only once if consistently biased. Verify nested sections over the full axial stroke.'
  self.sections=dict(measurements=a.visual,issues=issues)
  return json.loads(json.dumps(issues))
 def issues(self,stage,spec):return self.audit(stage).issues
 def clamp_friction(self,stage,spec):legacy.clamp_friction(stage,self.sp)
 def clamp_mass(self,stage,spec):
  a=self.audit(stage)
  for role,(lo,hi) in self.sp.get('mass_kg_by_role',{}).items():
   rel=a.anchors.get(role)
   if not rel:continue
   body=stage.GetPrimAtPath(stage.GetDefaultPrim().GetPath().AppendPath(rel))
   attr=UsdPhysics.MassAPI(body).GetMassAttr()
   if attr and attr.Get() is not None:
    v=attr.Get()
    if not lo<=v<=hi:attr.Set(float(np.clip(v,np.nextafter(np.float32(lo),np.float32(hi)),np.nextafter(np.float32(hi),np.float32(lo)))))
 def socket(self,stage,spec):
  a=self.audit(stage)
  if self.v1:
   import rule
   rule.socket(stage,self.sp,a)
  else:
   if 'fixture' not in a.anchors or 'mouth_world' not in a.anchors or 'pin' not in a.anchors:
    self.faults.append('Rebuild separate solid fixture and shaft with measurable blind opening and required edge wall.');return
   b=stage.GetPrimAtPath(stage.GetDefaultPrim().GetPath().AppendPath(a.anchors['fixture']))
   verts=legacy.visuals(stage,b).vertices
   if not len(verts) or not np.any(verts[:,2]>a.anchors['mouth_world'][2]+.001):
    self.faults.append('Reconstruct the required raised edge wall as closed material on the same fixed link as the blind opening, height above deck in mm '+str(spec.get('guard_height_mm'))+'. Keep the shaft separate.');return
   legacy.bore(stage,self.sp,a,True)
 def tray(self,stage,spec):
  a=self.audit(stage)
  if self.v1:
   import rule
   rule.tray(stage,self.sp,a)
  else:legacy.channels(stage,self.sp,a)
def validate(s):
 if re.search(r'\b(?:ext|int)_|case_id|syringe|sterile|surgical|scissor|needle|trocar|i4h|dvrk|franka|psm|forceps|clamp_tool|手术|持针|注射器|器械盒|/home/|holdout|probe_plan|seed.hex|\.usdc',s,re.I):raise ValueError('case/file reference')
def module(d,i):
 s=(d/FILES[i]).read_text();validate(s)
 tree=ast.parse(s);bad={'open','eval','exec','compile','getattr','setattr','globals','locals','vars','input','print','help','dir','breakpoint','exit','quit','Save','Export','ExportToString','Open','CreateNew','Load','GetRootLayer','GetSessionLayer','GetLayerStack','GetStage','SetEditTarget','RemovePrim','save','load','fromfile','tofile','memmap','ctypeslib','lib','v1','audit'}
 for n in ast.walk(tree):
  if isinstance(n,(ast.Import,ast.ImportFrom,ast.Global,ast.Nonlocal,ast.ClassDef,ast.With)):raise ValueError(type(n).__name__)
  name=n.id if isinstance(n,ast.Name) else (n.attr if isinstance(n,ast.Attribute) else '')
  if (isinstance(n,ast.Attribute) and name=='sp') or name.startswith('__') or name in bad:raise ValueError('unsupported '+name)
 ns={s:globals()[s] for s in ['np','math','Gf','Sdf','Usd','UsdGeom','UsdPhysics','Vt']}
 ns['__builtins__']={n:getattr(builtins,n) for n in 'abs all any bool dict enumerate float int isinstance len list max min range round set sorted str sum tuple zip Exception ValueError RuntimeError map filter reversed next iter type hasattr filter pow sum enumerate isinstance RuntimeError ArithmeticError KeyError TypeError IndexError AttributeError'.split()}
 exec(compile(tree,str(d/FILES[i]),'exec'),ns)
 return ns[['apply','checks'][i]]
def check_refs(st):
 for p in st.Traverse():
  a=p.GetAttribute('mjc:solref')
  if a and a.HasAuthoredValueOpinion():
   k,b=map(float,a.Get())
   assert (k>0 and b>0) or (-46080*(float(p.GetAttribute("mjc:solimp").Get()[1]) if p.GetAttribute("mjc:solimp").Get() is not None else .95)**2<=k<0 and -b>=2*math.sqrt(-k)-1e-6),('unstable direct reference',k,b)
def signature(st):
 assert st.GetDefaultPrim()
 b=[];j=[]
 for p in st.Traverse():
  if p.HasAPI(UsdPhysics.RigidBodyAPI):
   rb=UsdPhysics.RigidBodyAPI(p);m=UsdPhysics.MassAPI(p).GetMassAttr().Get()
   assert rb.GetRigidBodyEnabledAttr().Get() and not rb.GetKinematicEnabledAttr().Get() and m and m>0 and math.isfinite(m)
   b.append(str(p.GetPath()))
  if p.IsA(UsdPhysics.Joint):
   j.append((str(p.GetPath()),p.GetTypeName(),*[str(p.GetAttribute('physics:'+k).Get()) for k in ('lowerLimit','upperLimit','axis','jointEnabled')]))
 assert b
 return (b,j,UsdGeom.GetStageMetersPerUnit(st),str(UsdGeom.GetStageUpAxis(st)))
def build(d,src,sp,out,v1=False):
 out.parent.mkdir(parents=True,exist_ok=True)
 sp=normalize(sp)
 api=Interface(sp);api.v1=v1
 clean={k:v for k,v in sp.items() if k not in ('case_id','prompt','source','exp5_1_sha256')}
 spec=MappingProxyType(json.loads(json.dumps(clean)))
 def once():
  layer=Sdf.Layer.CreateAnonymous('scratch.usda')
  srcstage=Usd.Stage.Open(str(src))
  layer.TransferContent(srcstage.Flatten())
  st=Usd.Stage.Open(layer)
  before=signature(st)
  faults=mechanics.malformed(st)
  if faults:raise ValueError(' '.join(faults))
  module(d,0)(st,spec,api)
  check_refs(st)
  assert signature(st)==before,'rigid bodies/DOF change'
  sha=hashlib.sha256(layer.ExportToString().encode()).hexdigest()
  notes=module(d,1)(st,spec,api)
  assert isinstance(notes,list) and all(isinstance(x,str) for x in notes)
  assert sha==hashlib.sha256(layer.ExportToString().encode()).hexdigest() and dict(spec)==clean,'mutating check'
  return st,api.faults+mechanics.support_errors(st)+notes,sha
 initial=digest(src);st,notes,sha=once()
 assert digest(src)==initial
 assert st.Export(str(out))
 assert signature(Usd.Stage.Open(str(out)))==signature(st)
 write(out.parent/'unit.json',dict(footprints=api.footprints,links=api.links,envelope=api.envelope_result,joint_data=mechanics.joint_data(st),mesh=api.mesh,support=api.support,motion=api.motion,sections=api.sections,source_integrity=True,stage_roundtrip=True,positive_dynamic_bodies=True,immutable_limits=True,check_pure=True,static_issues=notes,source=initial,export=digest(out),harness=hashes(d)))
 return notes

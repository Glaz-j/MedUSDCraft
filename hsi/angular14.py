"""Offline geometric evidence. No engine state or probe information."""
from offline import *
from exp51_overlap import parts as scorer_parts
from exp51_geometry import visuals as scorer_visuals
def audit(stage):
 rows=[]
 for body in stage.Traverse():
  if not body.HasAPI(UsdPhysics.RigidBodyAPI):continue
  try:
   m=scorer_visuals(stage,body,local=True)
   count=len(scorer_parts(m))
   m.merge_vertices(merge_tex=True,merge_norm=True);m.remove_unreferenced_vertices()
   deg=np.bincount(m.edges_unique_inverse)
  except (TypeError,ValueError,IndexError):
   deg=np.array([],dtype=int);count=0
  rows.append(dict(link=str(body.GetPath()),closed_solids=count,open_edges=int((deg==1).sum()),nonmanifold_edges=int((deg>2).sum())))
 return rows

def solids(stage,body,tag):
 group={body}
 while True:
  size=len(group)
  for p in stage.Traverse():
   if not p.IsA(UsdPhysics.FixedJoint):continue
   j=UsdPhysics.FixedJoint(p)
   if j.GetJointEnabledAttr().Get() is False:continue
   pair={stage.GetPrimAtPath(path) for r in (j.GetBody0Rel(),j.GetBody1Rel()) for path in r.GetTargets()}
   if group & pair:group.update(pair)
  if len(group)==size:break
 cache=UsdGeom.XformCache()
 def include(p):
  if tag=='visual':return visible(p) and '/Collisions/' not in str(p.GetPath())
  return p.HasAPI(UsdPhysics.CollisionAPI) and UsdPhysics.CollisionAPI(p).GetCollisionEnabledAttr().Get()
 return [m for p in stage.Traverse() if include(p) and nearest_body(p) in group for m in components(p,cache,body)]
def field(mesh):
 # Keep extremal samples and stratify across all components.
 obj,fields,_=surfaces(mesh)
 clouds=[]
 for m in mesh:
  pts=np.vstack((m.vertices,m.triangles_center,m.vertices[m.edges_unique].mean(axis=1)))
  if len(pts)>600:
   pts=pts[np.unique(np.r_[np.arange(0,len(pts),int(np.ceil(len(pts)/600))),np.argmin(pts,axis=0),np.argmax(pts,axis=0)])]
  clouds.append(pts)
 return np.vstack(clouds),fields
def peak(cloud,fields,mats,offs,scale):
 # Work per receiving component. Near-fit exclusion only on perturbed poses,
 # only for that witness and component, never on the nominal sweep.
 pts=cloud@mats.transpose(0,2,1)+offs[:,None,:]
 maximum=[0.,0.];at=[None,None];arg=0
 for fn,(lo,hi) in fields:
  mask=np.all((pts>=lo-.15/scale)&(pts<=hi+.15/scale),axis=2)
  i,k=np.where(mask)
  if not len(k):continue
  v=np.ascontiguousarray(pts[i,k]);dst=vtkDoubleArray();dst.SetNumberOfTuples(len(v))
  fn.EvaluateFunction(numpy_to_vtk(v,deep=True),dst)
  vals=-vtk_to_numpy(dst)*scale
  if not np.isfinite(vals).all():raise ValueError('nonfinite distance')
  nominal=np.full(len(cloud),-np.inf);nominal[k[i==0]]=vals[i==0]
  for idx,valid in enumerate([i==0,(i!=0)&(np.abs(nominal[k])>.15+1e-8)]):
   z=np.where(valid,vals,-np.inf);m=int(np.argmax(z))
   if z[m]>maximum[idx]:
    maximum[idx]=float(z[m]);at[idx]=v[m]
    if idx:arg=int(i[m])
 return maximum,at,arg
_cache={}
def envelope(stage,n=25):
 assert n==25
 # Cache only by geometric content, including every joint transform, units,
 # visibility, collision flags and both link meshes. Drop documentation only.
 layer=stage.Flatten(False);layer.pseudoRoot.ClearInfo('documentation')
 key=hashlib.sha256(layer.ExportToString().encode()).digest()
 if key not in _cache:_cache[key]=compute(stage,n)
 return copy.deepcopy(_cache[key])
def compute(stage,n):
 scale=UsdGeom.GetStageMetersPerUnit(stage)*1000
 defects=integrity(stage)+[v for v in audit(stage) if not v['closed_solids']]
 out=[];expected=0
 for p in stage.Traverse():
  rev=p.IsA(UsdPhysics.RevoluteJoint)
  if not rev and not p.IsA(UsdPhysics.PrismaticJoint):continue
  expected+=2*n
  if defects:continue
  j=UsdPhysics.RevoluteJoint(p) if rev else UsdPhysics.PrismaticJoint(p)
  ids=[r.GetTargets() for r in (j.GetBody0Rel(),j.GetBody1Rel())]
  if not all(len(z)==1 for z in ids):continue
  a,b=[stage.GetPrimAtPath(r[0]) for r in ids]
  axis='XYZ'.index(str(j.GetAxisAttr().Get()));v=np.eye(3)[axis]
  x,y=[np.array(t.Get()) for t in (j.GetLocalPos0Attr(),j.GetLocalPos1Attr())]
  u,w=[quaternion(t.Get()) for t in (j.GetLocalRot0Attr(),j.GetLocalRot1Attr())]
  labels=['nominal'];rot=[np.eye(3)];trans=[np.zeros(3)]
  for h in range(3):
   for sign in (-1,1):
    s=sign*u.apply(np.eye(3)[h])
    if h!=axis or rev:
     labels.append('XYZ'[h]+f' {sign*.20:+.2f} mm');trans.append(s*.20/scale);rot.append(np.eye(3))
    if h!=axis:
     labels.append('XYZ'[h]+f' {sign*.5:+.1f} deg');rot.append(Rot.from_rotvec(s*np.deg2rad(.5)).as_matrix());trans.append(np.zeros(3))
  for tag in ('visual','collision'):
   pair=[solids(stage,z,tag) for z in (a,b)]
   if not all(pair):continue
   (ca,fa),(cb,fb)=map(field,pair)
   for q in np.linspace(j.GetLowerLimitAttr().Get(),j.GetUpperLimitAttr().Get(),n):
    m=np.array(rot)@(u*Rot.from_rotvec(v*np.deg2rad(q) if rev else np.zeros(3))*w.inv()).as_matrix()
    t=x+np.array(trans)-m@y+(0. if rev else u.apply(v*q))
    inv=m.transpose(0,2,1)
    f,pa,ia=peak(cb,fa,m,t,scale)
    g,pb,ib=peak(ca,fb,inv,-np.einsum('nij,nj->ni',inv,t),scale)
    h=1 if max(f[1],g[1])>.20 else 0
    arg=ia if f[1]>=g[1] else ib
    pos=pa[h] if f[h]>=g[h] else m[ib if h else 0]@pb[h]+t[ib if h else 0]
    out.append(dict(joint=str(p.GetPath()),link_a=str(a.GetPath()),link_b=str(b.GetPath()),joint_value=float(q if rev else q*scale),unit='deg' if rev else 'mm',kind=tag,penetration_mm=max(f[0],g[0]),perturbed_mm=max(f[1],g[1]),perturbation=labels[arg],point_a_mm=None if pos is None else (pos*scale).round(5).tolist(),samples=len(labels)))
 return dict(expected=expected,complete=bool(expected and len(out)==expected and not defects),rows=out,defects=defects)

"""Inactive SI metrology and geometry primitives, without rules or task identities."""
import math,numpy as np
from pxr import UsdGeom,UsdPhysics,Sdf,Gf
from exp51_geometry import nearest_body,rgba_mesh
from scipy.spatial.transform import Rotation
def attr(p,names):
 for name in names:
  a=p.GetAttribute(name)
  if a and a.HasAuthoredValueOpinion() and a.Get() is not None:return name,float(a.Get())
 return None,0.
def rot(q):return Rotation.from_quat([*q.GetImaginary(),q.GetReal()])
def joint_data(st):
 cache=UsdGeom.XformCache();out=[]
 scale=UsdGeom.GetStageMetersPerUnit(st)
 for p in st.Traverse():
  rev=p.IsA(UsdPhysics.RevoluteJoint)
  if not (rev or p.IsA(UsdPhysics.PrismaticJoint)):continue
  j=UsdPhysics.RevoluteJoint(p) if rev else UsdPhysics.PrismaticJoint(p)
  body=j.GetBody1Rel().GetForwardedTargets()
  if len(body)!=1:continue
  b=st.GetPrimAtPath(body[0])
  if not b:continue
  mass=UsdPhysics.MassAPI(b);m=float(mass.GetMassAttr().Get() or 0)
  x=np.asarray(j.GetLocalPos1Attr().Get())*scale
  v=rot(j.GetLocalRot1Attr().Get()).apply(np.eye(3)['XYZ'.index(str(j.GetAxisAttr().Get()))])
  inertia=None;source='unavailable'
  cm=mass.GetCenterOfMassAttr().Get();diag=mass.GetDiagonalInertiaAttr().Get()
  if diag is not None and min(diag)>0 and cm is not None and np.isfinite(cm).all():
   axis=rot(mass.GetPrincipalAxesAttr().Get()).inv().apply(v)
   inertia=float(np.dot(axis**2,diag)*scale**2+m*np.linalg.norm(np.cross(np.array(cm)*scale-x,v))**2)
   source='authored'
  elif m>0:
   shapes=[]
   for g in st.Traverse():
    if not g.HasAPI(UsdPhysics.CollisionAPI) or not UsdPhysics.CollisionAPI(g).GetCollisionEnabledAttr().Get() or nearest_body(g)!=b:continue
    try:
     mesh=rgba_mesh(g,cache,b);mesh.apply_scale(scale)
     if mesh.is_volume and mesh.volume>0:shapes.append(mesh)
    except (ValueError,TypeError,IndexError):continue
   if shapes:
    inertia=float(m*sum(v@a.moment_inertia@v+a.volume*np.linalg.norm(np.cross(a.center_mass-x,v))**2 for a in shapes)/sum(a.volume for a in shapes))
    source='uniform collider volume estimate'
  fname,f=attr(p,['newton:friction','mjc:frictionloss'])
  dname,d=attr(p,['newton:damping','mjc:damping'])
  aname,arm=attr(p,['newton:armature','physxJoint:armature','mjc:armature'])
  if rev and dname=='newton:damping':d*=180/math.pi
  drive='drive:'+('angular' if rev else 'linear')+':physics:'
  declared=attr(p,[drive+'maxForce'])[1]
  cap=.8 if rev else 7.
  if 0<declared<cap:cap=declared
  travel=abs(j.GetUpperLimitAttr().Get()-j.GetLowerLimitAttr().Get())*(math.pi/180 if rev else scale)
  if not np.isfinite([f,d,arm,travel,m]).all():raise ValueError('Nonfinite passive joint or limits')
  speed=travel/.65
  out.append(dict(path=str(p.GetPath()),angular=rev,cap=cap,friction=f,damping=d,armature=arm,friction_key=fname,damping_key=dname,armature_key=aname,
     drive_damping=attr(p,[drive+'damping'])[1]*(180/math.pi if rev else 1.),travel=travel,mean_speed=speed,passive=f+d*speed,fraction=(f+d*speed)/cap,mass=m,inertia=inertia,inertia_source=source))
 return out
def split_box(st,p,share):
 """Partition a Z-aligned box. Preserve orientation, exterior planes, material and total volume."""
 if not .05<=share<=.95 or not p.IsA(UsdGeom.Cube):raise ValueError('invalid partition')
 cache=UsdGeom.XformCache();m=np.array(cache.GetLocalToWorldTransform(p))
 k=int(np.argmax(abs(m[:3,2])))
 if abs(m[k,2])<1.e-10 or np.linalg.norm(np.delete(m[:3,2],k))>1.e-9 or np.linalg.norm(m[k,:2])>1.e-9:raise ValueError('not horizontal')
 inv=np.array(cache.GetLocalToWorldTransform(p.GetParent()).GetInverse())
 size=UsdGeom.Cube(p).GetSizeAttr().Get()
 thick=abs(m[k,2])*size
 new=p.GetPath().GetParentPath().AppendChild('ContactLayer')
 if st.GetPrimAtPath(new):raise ValueError('layer already exists')
 layer=st.GetRootLayer()
 if not Sdf.CopySpec(layer,p.GetPath(),layer,new):raise ValueError('layer copy failed')
 up=st.GetPrimAtPath(new)
 for prim,ratio,shift in [(up,share,1-share),(p,1-share,-share)]:
  a=m.copy();a[k,:3]*=ratio;a[3,2]+=shift*thick*.5
  UsdGeom.Xformable(prim).MakeMatrixXform().Set(Gf.Matrix4d((a@inv).tolist()))
 return up
def bearing(st):
 from support import support_samples
 cache=UsdGeom.XformCache();scale=1000*UsdGeom.GetStageMetersPerUnit(st);z='XYZ'.index(str(UsdGeom.GetStageUpAxis(st)))
 import exp52_compile as geom
 for row in support_samples(st):
  xy=np.array(row['hull_mm'])
  if len(xy)<3:continue
  x,y=xy.T
  radius=math.sqrt(abs(x@np.roll(y,1)-y@np.roll(x,1))/(2*math.pi))*.001
  if not radius>0:continue
  for p in st.Traverse():
   if not p.HasAPI(UsdPhysics.CollisionAPI) or not UsdPhysics.CollisionAPI(p).GetCollisionEnabledAttr().Get() or nearest_body(p)!=st.GetPrimAtPath(row['body']):continue
   if rgba_mesh(p,cache).bounds[0,z]*scale>row['base_mm']+.05:continue
   mat=geom.material(p)
   yield p,mat.GetPrim() if mat else None,radius
def horizontal(st):
 cache=UsdGeom.XformCache();out=[]
 for p in st.Traverse():
  if not p.IsA(UsdGeom.Cube) or not p.HasAPI(UsdPhysics.CollisionAPI) or not UsdPhysics.CollisionAPI(p).GetCollisionEnabledAttr().Get():continue
  m=np.array(cache.GetLocalToWorldTransform(p))
  if np.count_nonzero(abs(m[:3,2])>1e-9)!=1:continue
  lo,hi=rgba_mesh(p,cache).bounds*UsdGeom.GetStageMetersPerUnit(st)
  out.append((p,float(lo[2]),float(hi[2]),float(np.prod((hi-lo)[:2]))))
 return out
def malformed(st):
 out=[]
 for p in st.Traverse():
  if p.IsA(UsdGeom.Mesh):
   obj=UsdGeom.Mesh(p);pts=obj.GetPointsAttr().Get();counts=obj.GetFaceVertexCountsAttr().Get();idx=obj.GetFaceVertexIndicesAttr().Get()
   if not pts or not counts or not idx or min(counts)<3 or sum(counts)!=len(idx) or min(idx)<0 or max(idx)>=len(pts) or not np.isfinite(np.array(pts)).all():
    out.append('Reconstruct empty or malformed finite closed geometry at '+str(p.GetPath()))
 return out
def support_errors(st):
 bodies={p for p in st.Traverse() if p.HasAPI(UsdPhysics.RigidBodyAPI)}
 for p in st.Traverse():
  if p.HasAPI(UsdPhysics.CollisionAPI) and UsdPhysics.CollisionAPI(p).GetCollisionEnabledAttr().Get():bodies.discard(nearest_body(p))
 return ['Reconstruct missing solid collision volume at '+str(p.GetPath()) for p in sorted(bodies,key=str)]

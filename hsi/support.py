"""Read-only world-space metrology. No acceptance thresholds or decisions here."""
import numpy as np
from scipy.spatial import ConvexHull,QhullError
from pxr import UsdGeom,UsdPhysics
from exp51_geometry import nearest_body,GEOM_TYPES,rgba_mesh

def polygon(xy,com):
 pts=np.unique(np.round(xy,9),axis=0)
 try:
  hull=ConvexHull(pts)
  poly=pts[hull.vertices];nxt=np.roll(poly,-1,axis=0)
  a=poly-poly[0];b=nxt-poly[0]
  w=a[:,0]*b[:,1]-a[:,1]*b[:,0]
  center=poly[0]+np.sum((a+b)*w[:,None],axis=0)/(3*w.sum())
  eq=hull.equations
  margins=-(eq[:,:2]@com+eq[:,2]);i=int(margins.argmin())
  margin=float(margins[i]);inward=-eq[i,:2]
 except QhullError:
  center=pts.mean(axis=0)
  if len(pts)>1:
   v=pts[-1]-pts[0]
   center=pts[0]+np.clip((com-pts[0])@v/(v@v),0.,1.)*v
  margin=-float(np.linalg.norm(com-center))
  inward=(center-com)/(-margin) if margin<0 else np.zeros(2)
  poly=pts
 return dict(hull_mm=poly.tolist(),margin_mm=margin,offset_mm=(com-center).tolist(),inward=inward.tolist())

def support_samples(stage):
 cache=UsdGeom.XformCache();scale=1000*UsdGeom.GetStageMetersPerUnit(stage)
 z='XYZ'.index(str(UsdGeom.GetStageUpAxis(stage)).upper());xy=[i for i in range(3) if i!=z]
 connected=set();groups={}
 for p in stage.Traverse():
  if p.IsA(UsdPhysics.Joint):
   j=UsdPhysics.Joint(p)
   if j.GetJointEnabledAttr().Get() is not False:
    for rel in (j.GetBody0Rel(),j.GetBody1Rel()):connected.update(rel.GetForwardedTargets())
  if p.HasAPI(UsdPhysics.RigidBodyAPI):
   b=UsdPhysics.RigidBodyAPI(p)
   if b.GetRigidBodyEnabledAttr().Get() and not b.GetKinematicEnabledAttr().Get():groups[p]=[]
 for p in stage.Traverse():
  if p.GetTypeName() not in GEOM_TYPES or not p.HasAPI(UsdPhysics.CollisionAPI) or not UsdPhysics.CollisionAPI(p).GetCollisionEnabledAttr().Get():continue
  b=nearest_body(p)
  if b not in groups or b.GetPath() in connected:continue
  try:mesh=rgba_mesh(p,cache);mesh.apply_scale(scale)
  except (ValueError,IndexError,TypeError):continue
  if p.IsA(UsdGeom.Mesh):
   # Enabled convex collision shapes use a convex envelope.
   if UsdPhysics.MeshCollisionAPI(p).GetApproximationAttr().Get() in ('convexHull','none',None):mesh=mesh.convex_hull
   elif mesh.volume<0:mesh.invert()
  groups[b].append(mesh)
 rows=[]
 for b,shapes in groups.items():
  if b.GetPath() in connected:continue
  path=str(b.GetPath())
  if not shapes:continue
  c=UsdPhysics.MassAPI(b).GetCenterOfMassAttr().Get()
  if c is not None and np.isfinite(c).all():
   tx=np.array(cache.GetLocalToWorldTransform(b));com=(np.asarray(c)@tx[:3,:3]+tx[3,:3])*scale;source='authored'
  else:
   weights=[abs(m.volume) for m in shapes]
   if not sum(weights)>0:continue
   com=np.average([m.center_mass for m in shapes],weights=weights,axis=0);source='uniform collision volume estimate'
  pts=np.vstack([m.vertices for m in shapes]);base=pts[:,z].min()
  # Bearing patch search band is independent of the tolerance. Include entire near-horizontal
  # facets intersecting the low band, and the absolute minima even on round/point supports.
  low=[pts[pts[:,z]<=base+1e-6]]
  for m in shapes:
   ids=(m.face_normals[:,z]<-np.cos(np.deg2rad(10))) & (m.triangles[:,:,z].min(axis=1)<=base+.5)
   if ids.any():low.append(m.triangles[ids].reshape(-1,3))
  verts=np.unique(np.vstack(low),axis=0)
  if not np.isfinite(verts).all() or not np.isfinite(com).all():raise ValueError('nonfinite support '+path)
  rows.append(dict(body=path,axes=''.join('XYZ'[i] for i in xy),com_source=source,com_mm=com[xy].tolist(),
                   heights_mm=verts[:,z].tolist(),base_mm=float(base),**polygon(verts[:,xy],com[xy])))
 return rows

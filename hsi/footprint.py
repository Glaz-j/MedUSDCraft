"""Inactive SI metrology for dynamic support assemblies."""
import numpy as np
from scipy.spatial import ConvexHull,QhullError
from scipy.optimize import linprog
from exp51_geometry import nearest_body,rgba_mesh,GEOM_TYPES
from pxr import UsdPhysics,UsdGeom
from exp52_compile import material
from functools import lru_cache
@lru_cache(maxsize=512)
def radii(points):
 xy=np.array(points,dtype=float)
 if len(xy)<3:return (0.,0.,0.)
 try:h=ConvexHull(xy)
 except QhullError:return (0.,0.,0.)
 # Chebyshev disk via normalized halfspaces, enclosing disk via convex minimax.
 from scipy.optimize import minimize
 edges=h.equations
 lp=linprog([0,0,-1],A_ub=np.c_[edges[:,:2],np.ones(len(edges))],b_ub=-edges[:,2],bounds=[(None,None)]*3,method='highs')
 if not lp.success:raise ValueError('unsupported polygon')
 p=xy[h.vertices];o=p.mean(axis=0);s=np.linalg.norm(p-o,axis=1).max();p=(p-o)/s
 d=lambda q:np.sum((p-q[:2])**2,axis=1)
 fit=minimize(lambda q:q[2],[0,0,1],method='SLSQP',constraints=dict(type='ineq',fun=lambda q:q[2]-d(q)),tol=1e-10)
 outer=np.sqrt(d(fit.x).max())*s
 return tuple(float(x)*.001 for x in (np.sqrt(h.volume/np.pi),lp.x[2],outer))
def patches(st):
 z='XYZ'.index(str(UsdGeom.GetStageUpAxis(st)));scale=1000*UsdGeom.GetStageMetersPerUnit(st)
 cache=UsdGeom.XformCache()
 graph={};shapes={}
 for p in st.Traverse():
  if p.HasAPI(UsdPhysics.RigidBodyAPI):
   rb=UsdPhysics.RigidBodyAPI(p)
   if rb.GetRigidBodyEnabledAttr().Get() and not rb.GetKinematicEnabledAttr().Get():graph[p.GetPath()]=set()
 fixed=set()
 for p in st.Traverse():
  if p.IsA(UsdPhysics.Joint):
   j=UsdPhysics.Joint(p)
   if j.GetJointEnabledAttr().Get() is False:continue
   a,b=[r.GetForwardedTargets() for r in (j.GetBody0Rel(),j.GetBody1Rel())]
   ids=set(a+b)&set(graph)
   if not a or not b or not set(a+b)<=set(graph):fixed.update(ids)
   for x in ids:graph[x].update(ids)
  if p.GetTypeName() not in GEOM_TYPES or not p.HasAPI(UsdPhysics.CollisionAPI) or not UsdPhysics.CollisionAPI(p).GetCollisionEnabledAttr().Get():continue
  body=nearest_body(p)
  if not body or body.GetPath() not in graph:continue
  if p.IsA(UsdGeom.Mesh) and not UsdGeom.Mesh(p).GetPointsAttr().Get():continue
  xyz=np.asarray(rgba_mesh(p,cache).vertices)*scale
  if len(xyz) and np.isfinite(xyz).all():shapes.setdefault(body.GetPath(),[]).append((p,xyz))
 seen=set()
 for b in graph:
  if b in seen:continue
  group={b};pending=[b]
  while pending:
   new=graph[pending.pop()]-group;pending.extend(new);group.update(new)
  seen.update(group)
  if group&fixed:continue
  pairs=[v for i in sorted(group,key=str) for v in shapes.get(i,[])]
  if not pairs:continue
  base=min(a[:,z].min() for _,a in pairs)
  faces=[(p,a[a[:,z]<=base+.05]) for p,a in pairs if a[:,z].min()<=base+.05]
  xy=np.delete(np.vstack([x for _,x in faces]),z,axis=1)
  radii_m=radii(tuple(map(tuple,np.unique(xy.round(8),axis=0))))
  for p,_ in faces:
   mat=material(p)
   yield p,mat.GetPrim() if mat else None,*radii_m

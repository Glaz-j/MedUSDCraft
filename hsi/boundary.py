"""Exercise the candidate modules on fresh USD with synthetic anomalies."""
import base
import numpy as np,time
from pxr import Usd,UsdGeom,UsdPhysics,Gf
from mechanics import malformed,support_errors,bearing
from compiler import module,Interface
import trimesh
def boundary(slot):
 apply,checks=module(slot,0),module(slot,1)
 results={}
 class Synthetic(Interface):
  def audit(self,stage):
   from types import SimpleNamespace
   return SimpleNamespace(issues=[],anchors={},visual={})
  def socket(self,*a):pass
  def tray(self,*a):pass
  def clamp_mass(self,*a):pass
  def clamp_friction(self,*a):pass
 for kind in ('empty_vertices','no_collider','multiple','irregular','small','large','linear_joint','angular_joint'):
  t=time.perf_counter()
  st=Usd.Stage.CreateInMemory();UsdGeom.SetStageUpAxis(st,UsdGeom.Tokens.z);UsdGeom.SetStageMetersPerUnit(st,1.)
  root=UsdGeom.Xform.Define(st,'/Root');st.SetDefaultPrim(root.GetPrim())
  sp=dict(kind='socket',sockets=[],friction_range=[.1,1.])
  def body(n):
   b=UsdGeom.Xform.Define(st,'/Root/'+n).GetPrim()
   UsdPhysics.RigidBodyAPI.Apply(b);UsdPhysics.MassAPI.Apply(b).CreateMassAttr(.014)
   return b
  a=body('A')
  if kind.endswith('joint'):
   rev=kind=='angular_joint';b=body('B')
   for p in (a,b):
    for n in ('V','C'):
     g=UsdGeom.Cube.Define(st,p.GetPath().AppendChild(n));g.CreateSizeAttr(.003)
     if n=='C':UsdPhysics.CollisionAPI.Apply(g.GetPrim())
   j=(UsdPhysics.RevoluteJoint if rev else UsdPhysics.PrismaticJoint).Define(st,'/Root/J')
   j.CreateBody0Rel().SetTargets([a.GetPath()]);j.CreateBody1Rel().SetTargets([b.GetPath()])
   j.CreateAxisAttr('Z');j.CreateLowerLimitAttr(0);j.CreateUpperLimitAttr(60 if rev else .019)
   j.CreateLocalPos1Attr(Gf.Vec3f(.012,0,0))
   sp.update(kind='joint',joint_type=j.GetPrim().GetTypeName())
   from pxr import Sdf
   for name,v in [('newton:damping',.03 if rev else 40.),('mjc:damping',.01),('mjc:frictionloss',5.)]:j.GetPrim().CreateAttribute(name,Sdf.ValueTypeNames.Double).Set(v)
  elif kind!='no_collider':
   g=UsdGeom.Mesh.Define(st,'/Root/A/M')
   if kind=='empty_vertices':
    g.CreatePointsAttr([]);g.CreateFaceVertexCountsAttr([]);g.CreateFaceVertexIndicesAttr([])
   else:
    if kind=='irregular':m=trimesh.convex.convex_hull([[x*.001,y*.001,z*.001] for x,y in [(-4,-2),(3,-2),(4,1),(0,5),(-4,3)] for z in [0,4]])
    else:m=trimesh.creation.cylinder(radius=.002 if kind=='small' else .011,height=.015,sections=24)
    if kind=='multiple':m=trimesh.util.concatenate((m,m.copy().apply_translation([.024,0,0])))
    g.CreatePointsAttr(m.vertices.tolist());g.CreateFaceVertexCountsAttr([3]*len(m.faces));g.CreateFaceVertexIndicesAttr(m.faces.ravel().tolist())
   UsdPhysics.CollisionAPI.Apply(g.GetPrim())
   from pxr import UsdShade
   mat=UsdShade.Material.Define(st,'/Root/Material');UsdPhysics.MaterialAPI.Apply(mat.GetPrim())
   UsdShade.MaterialBindingAPI.Apply(g.GetPrim()).Bind(mat,materialPurpose='physics')
  api=Synthetic(sp);faults=malformed(st)+support_errors(st)
  assert bool(faults)==(kind in ('empty_vertices','no_collider'))
  apply(st,sp,api);notes=checks(st,sp,api);assert isinstance(notes,list)
  radii=[r for _,_,r in bearing(st)]
  patches=api.patches(st)
  if kind.endswith('joint') or kind in ('irregular','multiple','large','small'):assert patches and all(0<r<=a+1e-8 and a<=b+1e-8 for _,_,a,r,b in patches)
  joint=api.joint_data(st)
  dt=time.perf_counter()-t;assert dt<=3,kind
  results[kind]=dict(elapsed_s=dt,diagnostics=faults+notes,radii=radii,joint=joint)
 assert results['small']['radii'][0]<results['large']['radii'][0]
 return results
if __name__=='__main__':
 from base import H
 print(boundary(H))

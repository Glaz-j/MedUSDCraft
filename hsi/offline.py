"""Inactive library of geometry queries. No physics engine, trajectories or file input."""
import numpy as np
from pxr import UsdPhysics,UsdGeom
from scipy.spatial.transform import Rotation as Rot
from exp51_geometry import nearest_body,rgba_mesh,GEOM_TYPES
import trimesh
def components(p,cache,body=None):
 m=rgba_mesh(p,cache,body)
 if p.IsA(UsdGeom.Mesh) and UsdGeom.Mesh(p).GetOrientationAttr().Get()==UsdGeom.Tokens.leftHanded:m.invert()
 m.merge_vertices(merge_tex=True,merge_norm=True)
 return list(m.split(only_watertight=False,repair=False)) or [m]
def visible(p):
 return p.GetTypeName() in GEOM_TYPES and not p.HasAPI(UsdPhysics.CollisionAPI) and UsdGeom.Imageable(p).ComputeVisibility()!=UsdGeom.Tokens.invisible and bool(nearest_body(p))
def visuals(stage,body,local=True):
 cache=UsdGeom.XformCache()
 return [s for p in stage.Traverse() if visible(p) and nearest_body(p)==body for s in components(p,cache,body)]
def open_visuals(stage):
 return list(dict.fromkeys(x['path'] for x in integrity(stage) if x['kind']=='visual'))
from scipy.spatial import ConvexHull,QhullError
from vtkmodules.vtkFiltersCore import vtkImplicitPolyDataDistance
from vtkmodules.vtkCommonDataModel import vtkPolyData,vtkCellArray
from vtkmodules.vtkCommonCore import vtkPoints,vtkDoubleArray
from vtkmodules.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray,vtk_to_numpy
import fcl,hashlib,copy

def inspect(stage):
 cache=UsdGeom.XformCache();scale=UsdGeom.GetStageMetersPerUnit(stage)*1000
 result=[]
 for p in stage.Traverse():
  col=p.HasAPI(UsdPhysics.CollisionAPI) and UsdPhysics.CollisionAPI(p).GetCollisionEnabledAttr().Get()
  if not col and not visible(p):continue
  if p.GetTypeName() not in GEOM_TYPES:continue
  try:parts=components(p,cache)
  except (TypeError,ValueError,IndexError):
   result.append(dict(kind='collision' if col else 'visual',path=str(p.GetPath()),component=0,volume_mm3=0.,thickness_mm=0.,closed=False,winding_consistent=False,outward=False,valid=False));continue
  for i,m in enumerate(parts):
   pts=np.asarray(m.vertices)*scale;pts-=pts.mean(axis=0)
   vol=float(m.volume)*scale**3
   thick=None
   if col:
    try:
     hull=ConvexHull(pts);normals=hull.equations[:,:3]
     thick=min(float(np.min(np.ptp(pts@normals[j:j+256].T,axis=0))) for j in range(0,len(normals),256))
    except (QhullError,ValueError):thick=0.
   closed=bool(m.is_watertight)
   oriented=bool(m.is_winding_consistent)
   valid=closed and oriented and np.isfinite(vol) and vol>1.e-10
   if col:valid=valid and vol>=.01 and thick>=.05
   result.append(dict(kind='collision' if col else 'visual',path=str(p.GetPath()),component=i,volume_mm3=vol if closed else 0.,thickness_mm=thick,closed=closed,winding_consistent=oriented,outward=bool(vol>0),valid=bool(valid)))
 return result
def integrity(stage):return [x for x in inspect(stage) if not x['valid']]
def collision_meshes(stage):return [x for x in inspect(stage) if x['kind']=='collision' and stage.GetPrimAtPath(x['path']).IsA(UsdGeom.Mesh)]
def motion_report(stage,n=25):
 assert n==25
 defects=integrity(stage)
 count=sum(p.IsA(UsdPhysics.RevoluteJoint) or p.IsA(UsdPhysics.PrismaticJoint) for p in stage.Traverse())
 rows=[] if defects else _checked_sweep(stage,n)
 return dict(defects=defects,expected=count*n,complete=bool(count and len(rows)==count*n and not defects),rows=rows)
def sweep(stage,n=25):return motion_report(stage,n)['rows']

def quaternion(q):return Rot.from_quat([*q.GetImaginary(),q.GetReal()])
_motion={}
def _checked_sweep(stage,n=25):
 assert 3<=n<=81
 h=hashlib.sha256(str((n,UsdGeom.GetStageMetersPerUnit(stage))).encode())
 for p in stage.Traverse():
  if p.IsA(UsdPhysics.Joint):
   h.update(str((p.GetPath(),p.GetTypeName())).encode())
   for a in p.GetAttributes():h.update(str((a.GetName(),a.Get())).encode())
   for rel in p.GetRelationships():h.update(str((rel.GetName(),rel.GetTargets())).encode())
   for rel in [UsdPhysics.Joint(p).GetBody0Rel(),UsdPhysics.Joint(p).GetBody1Rel()]:
    for path in rel.GetTargets():
     mesh=visuals(stage,stage.GetPrimAtPath(path),local=True)
     for arr in (a for m in mesh for a in (m.vertices,m.faces)):
      h.update(str(arr.shape).encode());h.update(arr.tobytes())
 key=h.digest()
 if key not in _motion:_motion[key]=compute_sweep(stage,n)
 return copy.deepcopy(_motion[key])

def surfaces(mesh):
 solids=[(m,m.vertices) for m in mesh];sdf=[];cloud=[];model=fcl.BVHModel()
 if not solids:return None
 model.beginModel(sum(len(m.faces) for m,_ in solids),sum(len(m.vertices) for m,_ in solids))
 for m,pts in solids:
  verts=np.ascontiguousarray(m.vertices,dtype=float);faces=np.ascontiguousarray(m.faces,dtype=np.int32)
  model.addSubModel(verts,faces)
  vtkpts=vtkPoints();vtkpts.SetData(numpy_to_vtk(verts,deep=True))
  tris=vtkCellArray();tris.SetData(3,numpy_to_vtkIdTypeArray(faces.astype(np.int64).ravel(),deep=True))
  surf=vtkPolyData();surf.SetPoints(vtkpts);surf.SetPolys(tris)
  fn=vtkImplicitPolyDataDistance();fn.SetInput(surf)
  sdf.append((fn,m.bounds))
  cloud.append(np.vstack((pts,verts,m.triangles_center,m.vertices[m.edges_unique].mean(axis=1))))
 model.endModel()
 return (fcl.CollisionObject(model),sdf,np.vstack(cloud))

def depth(pts,fields):
 peak=0.;pos=None
 for fn,(lo,hi) in fields:
  v=np.ascontiguousarray(pts[np.all((pts>=lo)&(pts<=hi),axis=1)])
  if not len(v):continue
  dst=vtkDoubleArray();dst.SetNumberOfTuples(len(v))
  fn.EvaluateFunction(numpy_to_vtk(v,deep=True),dst)
  vals=vtk_to_numpy(dst);i=int(np.argmin(vals))
  if -vals[i]>peak:peak=float(-vals[i]);pos=v[i]
 return peak,pos

def compute_sweep(stage,n=25):
 out=[];scale=UsdGeom.GetStageMetersPerUnit(stage)*1000
 for p in stage.Traverse():
  rev=p.IsA(UsdPhysics.RevoluteJoint)
  if not rev and not p.IsA(UsdPhysics.PrismaticJoint):continue
  j=UsdPhysics.RevoluteJoint(p) if rev else UsdPhysics.PrismaticJoint(p)
  ids=[r.GetTargets() for r in (j.GetBody0Rel(),j.GetBody1Rel())]
  if not all(len(i)==1 for i in ids):continue
  a,b=[surfaces(visuals(stage,stage.GetPrimAtPath(r[0]),local=True)) for r in ids]
  if not a or not b:continue
  v=np.eye(3)['XYZ'.index(str(j.GetAxisAttr().Get()))]
  x,y=[np.array(t.Get()) for t in (j.GetLocalPos0Attr(),j.GetLocalPos1Attr())]
  u,w=[quaternion(t.Get()) for t in (j.GetLocalRot0Attr(),j.GetLocalRot1Attr())]
  for q in np.linspace(j.GetLowerLimitAttr().Get(),j.GetUpperLimitAttr().Get(),n):
   r=u*Rot.from_rotvec(v*np.deg2rad(q) if rev else np.zeros(3))*w.inv()
   t=x-r.apply(y)+(0. if rev else u.apply(v*q))
   inv=r.inv();b[0].setTransform(fcl.Transform(r.as_matrix(),t))
   gap=max(0.,float(fcl.distance(a[0],b[0],fcl.DistanceRequest(),fcl.DistanceResult())))*scale
   dab,pa=depth(r.apply(b[2])+t,a[1])
   dba,pb=depth(inv.apply(a[2]-t),b[1])
   if dba>dab:pa=r.apply(pb)+t
   mm=scale*max(dab,dba)
   value=float(q if rev else q*scale)
   row=dict(link_a=str(ids[0][0]),link_b=str(ids[1][0]),joint=str(p.GetPath()),joint_value=value,position=value,unit='deg' if rev else 'mm',penetration_mm=mm,overlap_mm=mm,min_distance_mm=0. if mm>0 else gap,point_a_mm=None if pa is None else (pa*scale).round(4).tolist())
   if not np.isfinite([mm,gap,value]).all():raise ValueError('nonfinite sweep')
   out.append(row)
 return out

def mesh_defects(stage):
 """Preflight welded topology on copies, never drop authored material."""
 out=[];cache=UsdGeom.XformCache();scale=UsdGeom.GetStageMetersPerUnit(stage)*1000
 for p in stage.Traverse():
  if not p.IsA(UsdGeom.Mesh):continue
  path=str(p.GetPath())
  collides=p.HasAPI(UsdPhysics.CollisionAPI) and UsdPhysics.CollisionAPI(p).GetCollisionEnabledAttr().Get()
  if not collides and UsdGeom.Imageable(p).ComputeVisibility()==UsdGeom.Tokens.invisible:continue
  try:m=rgba_mesh(p,cache)
  except (TypeError,ValueError,IndexError):
   out.append(dict(path=path,degenerate_or_duplicate=1,nonmanifold_or_open=0,tiny=0,invalid_solids=1));continue
  m.merge_vertices(merge_tex=True,merge_norm=True)
  if UsdGeom.Mesh(p).GetOrientationAttr().Get()==UsdGeom.Tokens.leftHanded:m.invert()
  area=m.area_faces*scale**2
  ok=(area>1e-10)&m.unique_faces()
  bad=int((~ok).sum())
  m.update_faces(ok);m.remove_unreferenced_vertices()
  edges=np.bincount(m.edges_unique_inverse) if len(m.faces) else np.array([])
  tiny=0;inconsistent=0
  for part in m.split(only_watertight=False,repair=False) if len(m.faces) else []:
   tiny+=int(abs(part.volume)*scale**3 < (.01 if collides else 1e-6))
   inconsistent+=int(not part.is_volume)
  if bad or tiny or inconsistent or not len(edges) or np.any(edges!=2):
   out.append(dict(path=path,degenerate_or_duplicate=bad,nonmanifold_or_open=int(np.sum(edges!=2)),tiny=tiny,invalid_solids=inconsistent))
 return out

def loaded_gap(stage,anchors,path):
 """Read-only actual sampled relative poses from a completed public or sealed trajectory."""
 from pathlib import Path
 ids=[anchors[k] for k in ('base','child')]
 parts=[stage.GetPrimAtPath(stage.GetDefaultPrim().GetPath().AppendPath(name)) for name in ids]
 cache=UsdGeom.XformCache()
 with np.load(Path(path),allow_pickle=False) as data:
  poses=data['poses'][:,[data['names'].tolist().index(name) for name in ids]]
 out={}
 for tag in ('visual','collider'):
  def solids(body):
   if tag=='visual':return visuals(stage,body)
   return [m for p in stage.Traverse() if p.HasAPI(UsdPhysics.CollisionAPI) and UsdPhysics.CollisionAPI(p).GetCollisionEnabledAttr().Get() and nearest_body(p)==body for m in components(p,cache,body)]
  a,b=[surfaces(solids(p)) for p in parts]
  if not a or not b or not len(poses):continue
  dist=[]
  for p1,p2 in poses:
   inv=Rot.from_quat(p1[3:]).inv();r=inv*Rot.from_quat(p2[3:])
   b[0].setTransform(fcl.Transform(r.as_matrix(),inv.apply(p2[:3]-p1[:3])))
   dist.append(max(0.,float(fcl.distance(a[0],b[0],fcl.DistanceRequest(),fcl.DistanceResult())))*1000)
  out[tag]=dict(samples=len(dist),min_gap_mm=min(dist),closest=int(np.argmin(dist)),positive_min_mm=min((x for x in dist if x>1.e-6),default=None),zero_count=sum(x<=1.e-6 for x in dist))
 return out

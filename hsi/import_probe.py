import newton, numpy as np,json,importlib.metadata as im
from newton.solvers import SolverMuJoCo
from newton.usd import SchemaResolverNewton,SchemaResolverPhysx,SchemaResolverMjc
from pxr import Usd,UsdGeom,UsdPhysics,Sdf,Vt,Gf
from pathlib import Path
s=Usd.Stage.CreateInMemory()
UsdGeom.SetStageMetersPerUnit(s,1.)
UsdGeom.SetStageUpAxis(s,UsdGeom.Tokens.z)
values=[([-36000.,-380.],6),([2/240.,1.6],4),([.0026,1.],3)]
imp=[.96,.998,.00035,.5,2.]
for i,(ref,dim) in enumerate(values):
 b=UsdGeom.Xform.Define(s,f'/Body{i}')
 b.AddTranslateOp().Set(Gf.Vec3d(i*.1,0,.1))
 UsdPhysics.RigidBodyAPI.Apply(b.GetPrim())
 UsdPhysics.MassAPI.Apply(b.GetPrim()).CreateMassAttr(.01)
 g=UsdGeom.Cube.Define(s,f'/Body{i}/Shape')
 g.CreateSizeAttr(.02)
 p=g.GetPrim()
 UsdPhysics.CollisionAPI.Apply(p)
 for k,v in [('solref',ref),('solimp',imp)]:p.CreateAttribute('mjc:'+k,Sdf.ValueTypeNames.DoubleArray).Set(Vt.DoubleArray(v))
 p.CreateAttribute('mjc:condim',Sdf.ValueTypeNames.Int).Set(dim)
b=newton.ModelBuilder()
SolverMuJoCo.register_custom_attributes(b)
b.add_usd(s,schema_resolvers=[SchemaResolverNewton(),SchemaResolverPhysx(),SchemaResolverMjc()],load_visual_shapes=False)
m=b.finalize(device='cuda:0')
solver=SolverMuJoCo(m,use_mujoco_contacts=True)
res={'versions':{k:im.version(k) for k in ['newton','mujoco-warp','mujoco']},'authored':values,'solimp':imp}
for kind,v in [('newton',m.mujoco),('mj',solver.mj_model),('mjw',solver.mjw_model)]:
 row={}
 for k in ['solref','solimp','condim']+(['solref_mode'] if kind=='newton' else []):
  a=getattr(v,('' if kind=='newton' and k!='solimp' else 'geom_')+k)
  row[k]=(a if isinstance(a,np.ndarray) else a.numpy()).tolist()
 res[kind]=row
 print(kind,row,flush=True)
 for ref,dim in values:
  j=np.flatnonzero(np.asarray(row['condim']).flatten()==dim)
  assert len(j)==1
  assert np.allclose(np.asarray(row['solref']).reshape(-1,2)[j],ref,atol=1e-9)
  assert np.allclose(np.asarray(row['solimp']).reshape(-1,5)[j],imp,atol=1e-9)
Path(__file__).with_name('import_probe.json').write_text(json.dumps(res,indent=2))

import newton, numpy as np,json,importlib.metadata as im,sys,math
from newton.solvers import SolverMuJoCo
from newton.usd import SchemaResolverNewton,SchemaResolverPhysx,SchemaResolverMjc
from pxr import Usd,UsdGeom,UsdPhysics,Sdf,Vt,Gf
from pathlib import Path
def model(s):
 b=newton.ModelBuilder()
 SolverMuJoCo.register_custom_attributes(b)
 b.add_usd(s,schema_resolvers=[SchemaResolverNewton(),SchemaResolverPhysx(),SchemaResolverMjc()],load_visual_shapes=False)
 m=b.finalize(device='cuda:0')
 solver=SolverMuJoCo(m,use_mujoco_contacts=True)
 return m,solver
def field(s,rev,i,mass=.015,length=.055):
 c=Gf.Vec3d(.45*i,0,.2)
 body=UsdGeom.Xform.Define(s,f'/Body{i}')
 body.AddTranslateOp().Set(c)
 UsdPhysics.RigidBodyAPI.Apply(body.GetPrim())
 api=UsdPhysics.MassAPI.Apply(body.GetPrim());api.CreateMassAttr(mass)
 size=np.array([length,.012,.01])
 g=UsdGeom.Cube.Define(s,f'/Body{i}/Shape')
 g.CreateSizeAttr(1.);g.AddScaleOp().Set(Gf.Vec3f(*size))
 UsdPhysics.CollisionAPI.Apply(g.GetPrim())
 g.AddTranslateOp().Set(Gf.Vec3d(.5,0,0))
 api.CreateCenterOfMassAttr(Gf.Vec3f(length*.5,0,0))
 api.CreateDiagonalInertiaAttr(Gf.Vec3f(*((sum(size**2)-size**2)*mass/12)))
 api.CreatePrincipalAxesAttr(Gf.Quatf(1))
 j=(UsdPhysics.RevoluteJoint if rev else UsdPhysics.PrismaticJoint).Define(s,f'/Joint{i}')
 j.CreateBody1Rel().SetTargets([body.GetPath()])
 j.CreateLocalPos0Attr(Gf.Vec3f(c));j.CreateLocalPos1Attr(Gf.Vec3f(0))
 j.CreateAxisAttr('Z' if rev else 'X')
 j.CreateLowerLimitAttr(-5. if rev else -.02);j.CreateUpperLimitAttr(75. if rev else .04)
 return j.GetPrim()
def stage():
 s=Usd.Stage.CreateInMemory()
 UsdGeom.SetStageMetersPerUnit(s,1.);UsdGeom.SetStageUpAxis(s,UsdGeom.Tokens.z)
 return s
def put(p,k,v):p.CreateAttribute(k,Sdf.ValueTypeNames.Double).Set(v)
def arrays(m,solver):
 return {k:np.asarray(v if isinstance(v,np.ndarray) else v.numpy()).ravel().tolist() for k,v in dict(newton=m.joint_armature,mj=solver.mj_model.dof_armature,mjw=solver.mjw_model.dof_armature,damping=solver.mjw_model.dof_damping,mjd=solver.mj_model.dof_damping).items()}
def probe():
 rows=[]
 for rev in (True,False):
  for keys in [[],['mjc'],['physxJoint'],['newton'],['mjc','physxJoint'],['mjc','physxJoint','newton']]:
   s=stage();p=field(s,rev,0)
   attrs={k+':armature':(.0006 if rev else .006)*(i+1) for i,k in enumerate(keys)}
   attrs['mjc:damping']=.075 if rev else 2.5
   for k,v in attrs.items():put(p,k,v)
   a=arrays(*model(s))
   print(rev,attrs,a,flush=True)
   rows.append(dict(rev=rev,attrs=attrs,arrays=a))
   for k in ['newton','mj','mjw']:assert np.allclose(a[k],list(attrs.values())[-2] if keys else 0,rtol=1.e-5)
   assert np.allclose(a['damping'],attrs['mjc:damping'])
 Path('rotor_import.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__' and len(sys.argv)==1:probe()
if __name__=='__main__' and len(sys.argv)>1:
 import warp as wp
 dst=Path(sys.argv[1])
 s=Usd.Stage.Open(str(dst/'suite.usda'))
 m,solver=model(s);a=arrays(m,solver)
 print(a,flush=True)
 print('joint labels',m.joint_label,flush=True)
 c=m.control(); x=m.state();y=m.state()
 def step():
  solver.step(x,y,c,None,1/480)
  solver.step(y,x,c,None,1/480)
 newton.eval_fk(m,m.joint_q,m.joint_qd,x)
 step()
 with wp.ScopedCapture(device='cuda:0') as capture:step()
 results=[]
 for offset in [0.,-.012,.012]:
  newton.eval_fk(m,m.joint_q,m.joint_qd,x)
  data=[]
  for target in [1.,0.]:
   base=x.joint_q.numpy().copy()
   for t in range(240):
    u=min((t+1)/156.,1.)
    goal=base+(target-base)*(.5-.5*math.cos(math.pi*u))
    q=x.joint_q.numpy();v=x.joint_qd.numpy()
    torque=np.clip(3.2*(goal-q)-.22*v,-.8,.8)+offset
    c.joint_f.assign(torque.astype('f'))
    wp.capture_launch(capture.graph)
    data.append(np.vstack((goal,x.joint_q.numpy(),x.joint_qd.numpy(),torque)))
  arr=np.stack(data)
  assert np.isfinite(arr).all()
  np.save(dst/f'wave{len(results)}.npy',arr)
  z=arr[:,1];speed=arr[:,2]
  high=z[239];low=z[-1];peak=abs(speed).max(0)
  tail=abs(speed[np.r_[216:240,456:480]]).max(0)
  rms=np.mean((z-arr[:,0])**2,axis=0)**.5
  ok=(high>.9)&(abs(low)<.1)&(peak<8)&(tail<.5)
  row=dict(offset=offset,high=high.tolist(),low=low.tolist(),peak=peak.tolist(),tail=tail.tolist(),rms=rms.tolist(),ok=ok.tolist())
  print(row,flush=True);results.append(row)
 (dst/'response.json').write_text(json.dumps(dict(arrays=a,labels=m.joint_label,results=results),indent=2))

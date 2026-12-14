from base import *
from compiler import module,Interface
from pxr import Usd,UsdGeom,UsdPhysics,Gf,Sdf
import math,numpy as np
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
def simulate(d,mode='rule'):
 out=d/'physics';out.mkdir(exist_ok=True,parents=True)
 if (out/'response.json').exists():return read(out/'response.json')
 st=stage()
 scenarios=[(.009,.031),(.016,.057),(.027,.085),(.1,.149),(.17,.17)]
 sp=dict(kind='joint',joint_type='PhysicsRevoluteJoint');api=Interface(sp)
 for i,(mass,length) in enumerate(scenarios):
  p=field(st,True,i,mass,length)
  put(p,'mjc:damping',.012)
 initial=api.joint_data(st)
 if mode=='rule':
  module(d,0)(st,sp,api)
 else:
  for row in initial:
   p=st.GetPrimAtPath(row['path'])
   floor=3.2/120**2
   if row['inertia']<floor and mode!='native':
    total=floor if mode=='freq' else max(floor,.22/240)
    put(p,'mjc:armature',total-row['inertia'])
    put(p,'mjc:damping',2*math.sqrt(3.2*total))
 current=api.joint_data(st)
 write(out/'properties.json',dict(start=initial,end=current,mode=mode))
 st.Export(str(out/'suite.usda'))
 with (out/'gpu.log').open('w') as log:subprocess.run(['bash',E/'gpu',out],check=True,stdout=log,stderr=log)
 return read(out/'response.json')
if __name__=='__main__':
 for mode in ['native','freq','pd']:simulate(E/'pilot'/mode,mode)

def cert(q,d):
 data=simulate(q)
 hist=simulate(d)
 prop=read(q/'physics/properties.json')
 base=read(d/'physics/properties.json')
 assert data['labels']==hist['labels']==[v['path'] for v in prop['end']]
 assert np.allclose(data['arrays']['mjw'],[v['armature'] for v in prop['end']])
 for i,(x,y) in enumerate(zip(prop['start'],prop['end'])):
  if x['inertia']>=3.2/120**2:assert x==y,'high inertia change'
  else:
   total=x['inertia']+y['armature']
   assert 3.2/120**2-1e-10<=total<=.22/240*1.3 and .98<=y['damping']/(2*math.sqrt(3.2*total))<=1.16,'check total inertia and passive critical damping'
   assert y['friction']==x['friction']
 def score(o):
  t=o['results']
  return dict(light=sum(sum(x['ok'][:3]) for x in t),heavy=sum(sum(x['ok'][3:]) for x in t),peak=max(max(x['peak'][:3]) for x in t),tail=max(max(x['tail'][:3]) for x in t),rms=float(np.mean([x['rms'][:3] for x in t])))
 a,b=score(hist),score(data)
 z=dict(before=a,after=b,changed=prop['end']!=base['end'],source=digest(q/'physics/suite.usda'),sha=digest(q/'physics/response.json'),prior=digest(d/'physics/response.json'))
 if not (q/'synthetic.json').exists():write(q/'synthetic.json',z,True)
 assert read(q/'synthetic.json')==z
 return z

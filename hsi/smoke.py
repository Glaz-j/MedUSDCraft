from green import *
from dryrun import prepare
from synthetic import cert
from audit_chain import audit_modules
from router import route
from boundary import boundary
print(audit_modules(H))
write(E/'h0_boundary.json',dict(count=8,tests=boundary(H)))
for k,rep in [(1,"""def tune_revolute(stage, spec, api):
    for row in api.joint_data(stage):
        inertia=row['inertia']
        if row['angular'] and inertia and 0<inertia<3.2/120**2:
            p=stage.GetPrimAtPath(row['path'])
            p.CreateAttribute('mjc:armature', Sdf.ValueTypeNames.Double).Set(.22/240-inertia)
            p.CreateAttribute('mjc:damping', Sdf.ValueTypeNames.Double).Set(2*math.sqrt(3.2*.22/240))
"""),(3,'def tune_tray(stage, spec, api):\n'+(E/'reference_floor.txt').read_text()),(4,"""def tune_socket(stage, spec, api):
    for c,m,a,i,o in api.patches(stage):
        if not m:continue
        u=c.GetAttribute('mjc:condim')
        if u:u.Set(6)
        for name in ('newton:rollingFriction','newton:torsionalFriction'):
            v=m.GetAttribute(name)
            if v and v.Get():v.Set(v.Get()*1.01)
""")]:
 r=route(None,k,1,None,None);q=E/'cache'/('smoke'+str(k));q.mkdir(exist_ok=True)
 write(q/'routing.json',dict(route=r))
 unit(q,H,dict(r,replacement=rep),None)
 from dryrun import run_all
 print(k,boundary(q).keys())
 for d in (R/'H0',B/'H0'):
  z=run_all(q,d,r['scope'])
  print([(c,round(x['elapsed_s'],4),len(x['notes'])) for c,x in z.items() if not x.get('reused')])
 if k==1:print(cert(q,R/'H0'))

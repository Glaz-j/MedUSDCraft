from paired import *
from copy import deepcopy
def sample(z):
 a=[dict(flags=[1,1,1,0,0,0],codes=['SETTLE_VELOCITY_HIGH'],actions={'x':1},errors=dict(settle_vel_mm_s=u),margin='HIGH' if u>=.5 else 'LOW_SETTLE_MARGIN' if u else 'SAFE') for u in list(z)+[0.]*(6-len(z))]
 return dict(detail=a,counts=list(map(sum,zip(*(r['flags'] for r in a)))),failures=6)
def check(a,b,x,y,ok):
 t=decide(a,b,x,y,dict(failure='SETTLE_VELOCITY_HIGH'),CASES,CASES,'spin')
 print(t['reason']);assert t['accepted']==ok
a=sample([1,1,1]);x=sample([.1,.1,.2]);bad=sample([1.2,1.1,1.1])
check(a,a,x,a,True);check(a,a,x,bad,False)
check(a,a,x,x,True);check(a,a,a,a,False)
check(sample([.4]),sample([.4]),sample([.3]),sample([.3]),True)
for i in range(6):
 b,y=deepcopy(a),deepcopy(x)
 b['detail'][0]['flags'][i]=1;y['detail'][0]['flags'][i]=0
 check(a,b,x,y,False)
y=deepcopy(x);y['detail'][1]['actions']['x']=0;check(a,a,x,y,False)
check(sample([0]),a,sample([.001]),x,False)
print('PAIRED GATE OK')

a=sample([0]);b=deepcopy(a)
a['detail'][0].update(cylinder_mm_s=[5]*3)
b['detail'][0].update(cylinder_mm_s=[3]*3)
a['detail'][0]['actions']['x']=0
for speed,accepted in [(3,True),(4,False),(4.000001,False)]:
 b['detail'][0]['cylinder_mm_s']=[2,3,speed]
 decision=decide(a,a,b,b,dict(failure='THIN_FLOOR_TUNNELING'),CASES[:1],CASES[:1],'tail')
 assert decision['accepted']==accepted
print('TERMINAL GATE OK')

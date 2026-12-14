"""Synthetic boundary cases for generated checks. No simulator input."""
from base import *
from pxr import Usd
class Sample:
 def __init__(self):self.pen=0.;self.gap=0.;self.profile=False;self.height=.05;self.margin=1.5;self.active=False
 count=1
 perturb=0.
 def link_audit(self,*a):return [dict(link='bad_shell',closed_solids=self.count,open_edges=17,nonmanifold_edges=23)]
 def envelope(self,*a):
  z=self.motion_report();z['rows']=[dict(r,kind=k,nonfit_clearance_mm=None,perturbed_mm=self.perturb if i==24 else 0.,perturbation='X +0.5 deg') for k in ('visual','collision') for i,r in enumerate(z['rows'])];z['load']=[];z['expected']=50;return z
 def joint_data(self,*a):return []
 def mesh_defects(self,*a):return []
 def issues(self,*a):return self.section_issues()
 def section_issues(self,*a):return [dict(field='chamber_profile',code='SPEC_HACKING_VIOLATION',detail='measured ID unavailable')] if self.profile else []
 def motion_report(self,*a):
  return dict(expected=25,complete=True,defects=[],rows=[dict(joint='joint',link_a='base',link_b='slider',joint_value=i,unit='mm',penetration_mm=self.pen if i==24 else 0.,min_distance_mm=self.gap,point_a_mm=[0.,0.,0.]) for i in range(25)])
 def support_samples(self,*a):
  if not self.active:return []
  return [dict(body='free',axes='XY',com_source='authored',com_mm=[.5,0],base_mm=0.,heights_mm=[0.,0.,self.height,0.],hull_mm=[[-2.,-2.],[2.,-2.],[2.,2.],[-2.,2.]],margin_mm=self.margin,offset_mm=[.5,0.],inward=[-1.,0.])]
def contract(slot,mech):
 from compiler import module
 checks=module(slot,1);s=Usd.Stage.CreateInMemory();api=Sample();log={}
 src=(slot/FILES[1]).read_text()
 sp=dict(kind='joint',joint_type='PhysicsPrismaticJoint',nominal_chamber_mm=18.555,stroke_mm=24.)
 if '.link_audit(' in src:
  api.count=0;msg=checks(s,sp,api);assert all(i in str(msg) for i in ('bad_shell','17','23')),('missing link/open/nonmanifold diagnostic',msg)
  log['welded']=msg;api.count=1
 if '.envelope(' in src:
  for typ in ('PhysicsPrismaticJoint','PhysicsRevoluteJoint'):
   for x in (.2,.201):
    api.perturb=x;msg=checks(s,dict(sp,joint_type=typ),api);assert bool(msg)==(x>.2),('perturbation threshold',x,msg)
  log['perturb']=True;api.perturb=0.
 if '.section_issues(' in src and not '.envelope(' in src:
  api.profile=True;msg=checks(s,sp,api);assert msg and '18.555' in str(msg) and any(w in str(msg).lower() for w in ('lumen','coaxial','annul','bore')),msg
  api.profile=False;log['profile']=msg
 if '.envelope(' in src or '.motion_report(' in (slot/FILES[1]).read_text():
  sp=dict(kind='joint',joint_type='PhysicsPrismaticJoint',nominal_chamber_mm=18.555,stroke_mm=24.)
  for p,g in [(0.,.001),(0.,0.),(.15,0.),(.151,0.)]:
   api.pen=p;api.gap=g
   msg=checks(s,sp,api);assert bool(msg)==(p>.15),('Only penetration >0.15 should fail a complete sound sweep',p,g,msg)
  api.pen=0.;api.profile=True;msg=checks(s,sp,api)
  assert msg and '18.555' in str(msg) and any(w in str(msg).lower() for w in ('lumen','coaxial','annul','bore')),('Missing chamber_profile field-specific nominal and bore instruction',msg)
  log.update(profile=msg,penetration_edges=True);api.profile=False
 if mech.startswith('support') or '.support_samples(' in (slot/FILES[1]).read_text():
  api.active=True
  for k in ('peg','tray','socket'):
   for h,m in [(.05,1.5),(.051,2.),(.01,1.49),(.01,-.1)]:
    api.height=h;api.margin=m;msg=checks(s,dict(kind=k),api)
    assert bool(msg)==(h>.05 or m<1.5),('Support check boundary',k,h,m,msg)
    if msg:log[k]=msg
 return log

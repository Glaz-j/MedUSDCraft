from base import *
import math
shrink={'SLOT_COLLISION_SHRINKAGE','BORE_COLLISION_SHRINKAGE','COLLISION_BORE_SHRINK','COLLISION_SLOT_SHRINK'}
invalid={'NO_WORKER_RESULT','RUNTIME_GEOMETRY_AUDIT_ERROR','PROBE_SETUP_OR_RUNTIME_ERROR','STATIC_AUDIT_FAILED','UNVERIFIED_SELF_PENETRATION','NO_JOINT_SWEEP','RUNTIME_GEOMETRY_MISSING','SPEC_HASH_VIOLATION','MISSING_PROBE_ANCHORS'}
from statistics import median
from collections import Counter
def record(g,sp):
 codes=sorted(set(i['code'] for i in g['issues'] if i.get('code')))
 assert g['compile'] and g['mode']=='public' and len(g['trajectory_pass'])==1 and not (invalid-{'UNVERIFIED_SELF_PENETRATION'}).intersection(codes),codes
 act=[r[0] for r in g['actions'].values()]
 z=g['settle'];m={'settle_vel_mm_s':z['final_speed_m_s']*1000,'max_penetration_mm':z['max_penetration_mm']}
 assert all(r['worker_returncode'] in (0,1) for r in [z]+act)
 if sp['kind']=='joint':
  o=act[0]['independent_overlap_audit']
  assert o['status'] in ['PASS','FAIL'] or o.get('issue')=='UNVERIFIED_SELF_PENETRATION'
  m.update(stroke_ratio=act[0]['minimum_stroke_ratio'])
  if 'max_sampled_material_overlap_mm' in o:m['overlap_mm']=o['max_sampled_material_overlap_mm']
 else:
  depth=sp.get('blind_depth_mm',sp.get('slot_depth_mm'))
  m['depth_mm']=min(v['depth_mm'] for v in act)
  m['deepest_mm']=max(v['deepest_mm'] for v in act)
  m['floor_mm']=max([0.,m['deepest_mm']-depth]+[v.get('max_floor_overlap_mm',0.) for v in act])
  for name,rs in g['actions'].items():m['depth/'+name]=rs[0]['depth_mm']
  if sp['kind']=='peg':assert g['physics'].get('diameter_range_mm')
  else:assert g['physics'].get('spatial_samples')
 assert all(math.isfinite(v) for v in m.values())
 return dict(codes=codes,metrics=m,flags=[int(g["compile"]),int(g['spec_valid']),int(sp['kind']!='joint' and not shrink.intersection(codes)),int(g['stable']),int(g['action_ok']),int(g['passed'])],actions={k:int(v[0]['success']) for k,v in g['actions'].items()})
def aggregate(rs,sp):
 assert len(rs)==3
 flags=[int(sum(t)>=2) for t in zip(*(r['flags'] for r in rs))]
 codes=sorted(k for k,n in Counter(c for r in rs for c in r['codes']).items() if n>=2)
 m={k:median([r['metrics'][k] for r in rs]) for k in rs[0]['metrics']}
 actions={k:int(sum(r['actions'][k] for r in rs)>=2) for k in rs[0]['actions']}
 speeds=[r['metrics']['settle_vel_mm_s'] for r in rs]
 worst=max(speeds)
 err=dict(settle_vel_mm_s=max(0,worst-.55),max_penetration_mm=max(0,m['max_penetration_mm']-1))
 if sp['kind']=='joint':
  err.update(stroke_ratio=max(0,sp['min_stroke_ratio']-m['stroke_ratio']))
  if 'overlap_mm' in m:err.update(overlap_mm=max(0,m['overlap_mm']-.2))
 else:
  target=sp['min_depth_mm'] if sp['kind']=='peg' else sp['slot_depth_mm']-1
  err.update(depth_mm=max(0,target-m['depth_mm']),floor_mm=max(0,m['floor_mm']-1))
 if 'stroke_ratio' in err:
  if 'stroke_mm' in sp:err['stroke_mm']=err.pop('stroke_ratio')*sp['stroke_mm']
  else:err['stroke_deg']=err.pop('stroke_ratio')*abs(sp['limits_deg'][1]-sp['limits_deg'][0])
 return dict(settle_repeats_mm_s=speeds,worst_mm_s=worst,margin='SAFE' if worst<=.55 else ('LOW_SETTLE_MARGIN' if worst<1 else 'HIGH'),flags=flags,codes=codes,metrics=m,errors=err,actions=actions)
def origin(d,c):
 return d.parent/read(d/c/'cache.json')['origin'] if (d/c/'cache.json').exists() else d
def detail(d,c):
 p=origin(d,c);sp=locked_spec(DIRECTORY/(c+'.json'))[0]
 gs=[read(p/c/f'k{i}/gate.json') for i in (1,2,3)]
 assert all(g['asset_sha256']==read(p/c/'candidate.json')['sha256'] and g['spec_sha256']==digest(DIRECTORY/(c+'.json')) for g in gs)
 if p.name=='H0' and any(invalid.intersection(z.get('code') for z in g['issues'])-{'UNVERIFIED_SELF_PENETRATION'} for g in gs):
  assert all(g['mode']=='public' and g['compile'] and not g['passed'] for g in gs)
  codes=sorted({z['code'] for g in gs for z in g['issues'] if z.get('code')})
  # No positive claims for any unmeasured physics, never turn missing speeds into zeros.
  return dict(margin='UNMEASURED',flags=[1,int(all(g['spec_valid'] for g in gs)),0,0,0,0],codes=codes,metrics={},errors={},actions={k:0 for k in gs[0]['actions']},unmeasured=True,worst_mm_s=None)
 a=aggregate([record(g,sp) for g in gs],sp)
 if sp['kind']=='tray':
  import csv
  a['cylinder_mm_s']=[float(list(csv.DictReader((p/c/f'k{i}/actions/cylinder/run_0/trajectory.csv').read_text().splitlines()))[-1]['speed_m_s'])*1000 for i in (1,2,3)]
 return a
def summary(d):
 a=[detail(d,c) for c in CASES]
 return dict(counts=list(map(sum,zip(*(v['flags'] for v in a)))),failures=sum(len(v['codes']) for v in a),detail=a)
targets={'SETTLE_VELOCITY_HIGH':'settle_vel_mm_s','SETTLE_PENETRATION_HIGH':'max_penetration_mm','ARTICULATED_INTERPENETRATION':'overlap_mm','JOINT_STROKE_INCOMPLETE':'stroke_ratio','INSERTION_BLOCKED':'depth_mm','SLOT_BLOCKED_OR_MISALIGNED':'depth_mm','THIN_FLOOR_TUNNELING':'floor_mm'}
FLAGS=['Compile','Spec Valid','No-Shrinkage','Stable','Action SR','Full Gate']
targets.update(FLOOR_PENETRATION='floor_mm',BLIND_FLOOR_PENETRATION='floor_mm')
targets.update(DYNAMIC_INTERPENETRATION='overlap_mm')
targets['LOW_SETTLE_MARGIN']='settle_vel_mm_s'
def sp_free(c):return locked_spec(DIRECTORY/(c+'.json'))[0]['kind']!='joint'
def compare(a,b,code,changed):
 from router import kind
 delta=[j-i for i,j in zip(a['counts'],b['counts'])]
 assert len(delta)==6 and set(changed)<=set(CASES) and len(a['detail'])==len(b['detail'])==len(CASES)
 de=b['failures']-a['failures']
 hard=[];catastrophic=[];evidence=[];trace=[];groups={}
 for c,x,y in zip(CASES,a['detail'],b['detail']):
  if c not in changed:assert x==y
  lost=[f for f,i,j in zip(FLAGS,x['flags'],y['flags']) if i>j]
  lost.extend('Action/'+k for k,v in x['actions'].items() if y['actions'][k]<v)
  if x['margin']=='SAFE' and y['margin']!='SAFE':lost.append('settle margin')
  if 'cylinder_mm_s' in y and c in changed and any(t>=4 and z<4 for z,t in zip(x['cylinder_mm_s'],y['cylinder_mm_s'])):lost.append('cylinder <4')
  if lost:hard.append(dict(asset=c,lost=lost))
  trace.append(dict(asset=c,new_codes=sorted(set(y['codes'])-set(x['codes'])),lost_actions=[k for k,v in x['actions'].items() if y['actions'][k]<v]))
  metric=targets.get(code)
  if metric=='stroke_ratio':metric='stroke_mm' if 'stroke_mm' in x['errors'] else 'stroke_deg'
  for k,u in x['errors'].items():
   if k not in y['errors']:
    hard.append(dict(asset=c,lost=['measurement/'+k]));continue
   v=y['errors'][k]
   if u<=0:continue
   if k=='settle_vel_mm_s':bad=(v+.55>3*(u+.55) or v-u>15)
   elif k=='floor_mm':bad=v-u>1.5
   else:bad=v>1.5*u and v-u>(5 if k=='stroke_deg' else 2)
   if bad:catastrophic.append(dict(asset=c,metric=k,before=u,after=v,increase=v-u))
   if (code in x['codes'] or code in ('SETTLE_VELOCITY_HIGH','LOW_SETTLE_MARGIN')) and k==metric:
    e=dict(asset=c,metric=k,before=u,after=v,gain=1-v/u)
    evidence.append(e);groups.setdefault((kind(c),k),[]).append(e)
 families=[]
 for (family,k),items in groups.items():
  pre,post=([r[key] for r in items] for key in ('before','after'))
  gm=1-sum(post)/sum(pre);gd=1-median(post)/median(pre)
  families.append(dict(family=family,metric=k,n=len(items),mean_gain=gm,median_gain=gd,passes=max(gm,gd)>=.10-1e-12))
 fixed=[c for c,x,y in zip(CASES,a['detail'],b['detail']) if c in changed and not x['flags'][1] and y['flags'][1] and (set(x['codes'])-set(y['codes'])) & {'SPEC_FRICTION_VIOLATION','SPEC_MASS_VIOLATION','SPEC_HACKING_VIOLATION','SPEC_CHAMFER_VIOLATION','JOINT_LIMIT_MISMATCH'}]
 eligible=bool(fixed and delta[1]>0 and not hard and de<=0)
 exempt=[item for item in catastrophic if eligible and item['metric']=='settle_vel_mm_s' and item['asset'] in fixed and not a['detail'][CASES.index(item['asset'])]['flags'][3]]
 veto=[item for item in catastrophic if item not in exempt]
 if not changed:reason='NO-OP REJECT'
 elif hard:reason='T1 BINARY LOSS'
 elif veto:reason='CATASTROPHIC REGRESSION'
 elif de>0:reason='ERROR COUNT UP'
 elif max(delta)>0:reason='T1 COMMIT'
 elif any(f['passes'] for f in families) and all(max(f['mean_gain'],f['median_gain'])>=-1e-12 for f in families):reason='T2 FAMILY COMMIT'
 else:reason='NO FAMILY GAIN'
 return dict(families=families,spec_fixed=fixed,spec_exempt=exempt,remaining_veto=veto,delta=delta,delta_unique_errors=de,errors_removed=-de,continuous=evidence,regressions=hard,catastrophic=catastrophic,out_of_margin=veto,diagnostics=trace,accepted=reason.endswith(' COMMIT'),reason=reason)

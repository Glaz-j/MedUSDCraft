from metrics import *
def decide(a,b,x,y,r,changed,changedB,mechanism,synthetic=None):
 results=[compare(l,h,r['failure'],cs) for l,h,cs in ((a,x,changed),(b,y,changedB))]
 reasons=[]
 for name,t,after,cs in zip('AB',results,(x,y),(changed,changedB)):
  if any(c in cs and 'UNVERIFIED_SELF_PENETRATION' in row['codes'] for c,row in zip(CASES,after['detail'])):reasons.append(name+' UNVERIFIED')
  if t['regressions'] or t['remaining_veto'] or t['delta_unique_errors']>0:reasons.append(name+' '+t['reason'])
  if any(max(f['mean_gain'],f['median_gain'])< -1e-12 for f in t['families']):reasons.append(name+' TARGET FAMILY WORSE')
  if mechanism in ('tail','floor','split') and any(max(v.get('cylinder_mm_s',[0]))>=4 for v in after['detail']):reasons.append(name+' CYLINDER SPEED')
  if mechanism in ('closure','sweep','relief') and (not cs or not any(locked_spec(DIRECTORY/(c+'.json'))[0]['kind']=='joint' for c in cs)):reasons.append(name+' NO JOINT DIFF')
 gain=False
 if mechanism=='rotor':
  pre,post=synthetic['before'],synthetic['after']
  if post['light']<9 or post['heavy']<6:reasons.append('SYNTHETIC INSTABILITY')
  gain=synthetic['changed'] and (post['light']>pre['light'] or post['rms']<=.90*pre['rms'])
 if not changed and not changedB and not (synthetic and synthetic['changed']):reasons.append('NO-OP REJECT')
 # One certifiable new coverage event, with real joint changes and no regressions.
 # Terminal speed margin is a separate physical target, not a whole-asset pass.
 terminal=any(max(v.get('cylinder_mm_s',[0]))>=4. for src in (a,b) for v in src['detail'])
 terminal=terminal and mechanism in ('tail','floor','split') and all(max(v.get('cylinder_mm_s',[0]))<4 for src in (x,y) for v in src['detail'])
 recovered=any(any(w['actions'][k]>t for k,t in v['actions'].items()) for src,dst in ((a,x),(b,y)) for v,w in zip(src['detail'],dst['detail']))

 restored=any(v.get('unmeasured') and not w.get('unmeasured') for src,dst in ((a,x),(b,y)) for v,w in zip(src['detail'],dst['detail']))
 if reasons:reason=' | '.join(reasons)
 elif any(t['accepted'] for t in results):reason='DUAL NONINFERIOR + '+next(t['reason'] for t in results if t['accepted'])
 elif gain:reason='DUAL NONINFERIOR + SYNTHETIC STABILITY OR TRACKING'
 elif restored and mechanism=='integrity' and not any(v.get('unmeasured') for src in (x,y) for v in src['detail']):reason='DUAL NONINFERIOR + RESTORED MEASUREMENT'
 elif terminal and recovered:reason='DUAL NONINFERIOR + CYLINDER MARGIN AND SUBACTION'
 elif mechanism in ('closure','sweep','relief'):
  # New mandatory coverage is valuable independently of score. Never count as a binary/T2 gain.
  reason='DUAL NONINFERIOR + NEW COVERAGE'
 else:reason='NO FAMILY GAIN'
 return dict(accepted=reason.startswith('DUAL '),reason=reason,A=results[0],B=results[1],delta=results[0]['delta'],deltaB=results[1]['delta'],errors_removed=sum(t['errors_removed'] for t in results))

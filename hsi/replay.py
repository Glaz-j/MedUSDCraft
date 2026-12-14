from base import *
from metrics import origin
from run_exp51 import ENV,ISAAC_PY
from concurrent.futures import ThreadPoolExecutor
def tasks(d):
 for c in CASES:
  p=origin(d,c)/c/'k1'
  if not (p/'gate.json').exists():continue
  g=read(p/'gate.json')
  assert g['mode']=='public' and g['spec_sha256']==digest(DIRECTORY/(c+'.json'))
  from metrics import invalid
  if any(z.get('code') in invalid-{'UNVERIFIED_SELF_PENETRATION'} for z in g['issues']):continue
  kind=locked_spec(DIRECTORY/(c+'.json'))[0]['kind']
  probes=[('stable',None)] if kind=='peg' or not g['stable'] else []
  if kind=='joint':probes.append(('joint',None))
  if kind=='tray':probes.append(('tray',max(g['actions'],key=lambda t:g['actions'][t][0]['deepest_mm'])))
  for probe,tool in probes:
   yield (c,p,probe,tool,E/'public_states'/d.parent.name/origin(d,c).name/c/(tool or probe))
def one(task):
 c,p,probe,tool,out=task
 if (out/'record.json').exists():return
 out.mkdir(exist_ok=True,parents=True)
 asset=read(p.parent/'candidate.json')['asset']
 assert digest(asset)==read(p/'gate.json')['asset_sha256']
 cmd=[ISAAC_PY,'-Bu',E/'state_log.py','--case',c,'--gate-spec',DIRECTORY/(c+'.json'),'--asset',asset,'--static',p/'static.json','--out',out,'--probe',probe,'--headless']
 if tool:cmd+=['--tool',tool]
 with (out/'worker.log').open('w') as f:r=subprocess.run(cmd,env=ENV,stdout=f,stderr=f,timeout=300)
 ref=(p/'settle' if probe=='stable' else p/'actions'/(tool or probe)/'run_0')/'trajectory.csv'
 assert r.returncode in (0,1) and (out/'states.json').is_file() and (out/'trajectory.csv').is_file(),out
 write(out/'record.json',dict(public=True,asset=digest(asset),source=digest(ref),csv=digest(out/'trajectory.csv'),identical=digest(ref)==digest(out/'trajectory.csv'),states=digest(out/'states.json'),logger=digest(E/'state_log.py')),True)
 print('replay',out,read(out/'record.json')['identical'],flush=True)
def capture(d):
 with ThreadPoolExecutor(3) as pool:list(pool.map(one,tasks(d)))
if __name__=='__main__':capture(R/'H0')

"""Additional unscored public replay. Listen only to returns from the unmodified observer."""
import sys,json
from pathlib import Path
out=Path(sys.argv[sys.argv.index('--out')+1]).resolve()
home=Path(__file__).resolve().parent
assert out.is_relative_to(home/'public_states') and not {'--injection','--perturb'}.intersection(sys.argv)
sys.path.insert(0,str(home.parent/'harness'))
import exp51_newton as worker
from run_exp51 import CASES
assert sys.argv[sys.argv.index('--case')+1] in CASES
import numpy as np
from scipy.spatial.transform import Rotation
probe=sys.argv[sys.argv.index('--probe')+1]
frames=[];contacts=[];meta={}
snapshot=worker.Observer.snapshot.__code__
contact=worker.Observer.contact_step.__code__
def listen(code,offset,value):
 ob=sys._getframe(1).f_locals['self']
 if not meta:
  ty=ob.model.shape_type.numpy()
  shapes={i:dict(body=ob.indices_rev.get(int(b),'support'),primitive=worker.newton.GeoType(int(ty[i])).name) for i,b in enumerate(ob.shape_body)}
  for label,key,v in ob.hulls:
   idx=ob.native_geom_names.index(label)
   shapes[idx]['span_mm']=(1000*np.ptp(v,axis=0)).tolist()
  meta.update(order=ob.body_order,shapes=shapes,com_local=ob.model.body_com.numpy()[ob.indices].tolist())
 if code==snapshot:
  if probe=='joint':return
  p,v=value
  com=Rotation.from_quat(p[:,3:]).apply(meta['com_local'])+p[:,:3]
  frames.append(dict(com=com.tolist(),velocity=v.tolist()))
 elif code==contact:
  frame=[];contacts.append(frame)
  n=int(ob.nacon.numpy()[0])
  if not n:return
  geo=ob.contact.geom.numpy()[:n];depth=ob.contact.dist.numpy()[:n]
  pos=ob.contact.pos.numpy()[:n];normal=ob.contact.frame.numpy()[:n].reshape(n,-1)[:,:3]
  for j in np.flatnonzero((depth<0)&(geo[:,0]>=0)&(geo[:,1]>=0)):
   pair=list(map(int,ob.geom[geo[j]]))
   if min(pair)<0:continue
   aa,bb=[meta['shapes'][i]['body'] for i in pair]
   if probe=='tray' and not any(b.startswith('probe:') for b in (aa,bb)):continue
   frame.append([pair,float(depth[j]),pos[j].tolist(),normal[j].tolist()])
mon=sys.monitoring
mon.use_tool_id(3,'public states')
mon.register_callback(3,mon.events.PY_RETURN,listen)
for fn in ([snapshot] if probe=='stable' else [snapshot,contact]):
 mon.set_local_events(3,fn,mon.events.PY_RETURN)
rc=worker.main()
if meta:
 (out/'states.json').write_text(json.dumps(dict(meta=meta,frames=frames,contacts=contacts),allow_nan=False,separators=(',',':')))
sys.exit(rc)

"""Extract only public trajectories and state logs. No call to solver, evaluator or candidate author."""
from base import *
from metrics import origin
from replay import tasks
import csv,numpy as np
def csvrows(p):
 with p.open() as f:return [{k:float(v) if k!='phase' else v for k,v in r.items()} for r in csv.DictReader(f)]
def settlement(rows,raw,anchors):
 names=raw['meta']['order'];a=raw['frames'][-len(rows):]
 v=np.array([r['velocity'] for r in a]);com=np.array([r['com'] for r in a])*1000
 speed=np.linalg.norm(v[:,:,:3],axis=2)*1000
 assert np.allclose(speed.max(axis=1),[r['max_speed_m_s']*1000 for r in rows],atol=1e-5)
 def at(i,b):
  w=v[-60:,b,:3]*1000;z=w[:,2];s=np.sign(z[abs(z)>.02])
  flips=int(np.sum(s[1:]!=s[:-1]))
  centered=z-z.mean();power=abs(np.fft.rfft(centered))**2;power[0]=0;idx=int(np.argmax(power))
  ratio=float(power[idx]/max(1e-18,power.sum()))
  drift=float(np.linalg.norm(w[:,:2].sum(axis=0))/max(1e-12,np.linalg.norm(w[:,:2],axis=1).sum()))
  tag='periodic_vertical' if flips>=4 and ratio>.4 else ('directed_xy' if drift>.7 and np.linalg.norm(w[:,:2].mean(axis=0))>.05 else 'mixed_or_unresolved')
  return dict(index=int(b),role=('base' if names[b] in (anchors.get('fixture'),anchors.get('base')) else ('joint_child' if 'child' in anchors else 'free')),time_s=rows[i]['time_s'],linear_mm_s=(1000*v[i,b,:3]).tolist(),angular_rad_s=v[i,b,3:].tolist(),speed_mm_s=float(speed[i,b]),dz_com_mm=float(com[-1,b,2]-com[0,b,2]),tail=tag,vertical_flips=flips,dominant_vz_Hz=idx*4,spectral_fraction=ratio,xy_directionality=drift)
 i,b=np.unravel_index(np.argmax(speed[-24:]),speed[-24:].shape)
 return dict(terminal=at(-1,np.argmax(speed[-1])),last100ms_peak=at(int(i)-24,b),bodies=[at(-1,j) for j in range(len(names))])
def sink(rows,depth):
 j=max(range(len(rows)),key=lambda i:rows[i]['sink_mm'])
 t=[r['sink_mm']-depth for r in rows[-60:]]
 return dict(index=j,time_s=rows[j]['time_s'],peak_signed_mm=rows[j]['sink_mm']-depth,excess_mm=max(0.,rows[j]['sink_mm']-depth-1),collision_at_peak_mm=rows[j]['collision_sink_mm']-depth,tail_median_signed_mm=float(np.median(t)),tail_range_mm=float(np.ptp(t)),impact_above_tail_mm=float(rows[j]['sink_mm']-depth-np.median(t)))
def impact(rows,raw,depth):
 result=sink(rows,depth);j=result['index'];meta=raw['meta'];names=meta['order'];shapes=meta['shapes'];frames=raw['frames'][-len(rows):]
 def get(i):
  hits=[]
  if i<=0:return None
  for pair,dist,point,norm in raw['contacts'][i-1]:
   x,y=[shapes[str(k)] for k in pair]
   if abs(norm[2])<.8 or not all(z['body'] in names for z in (x,y)):continue
   floor=x if not x['body'].startswith('probe:') else y
   def vel(z):
    b=names.index(z['body']);v=frames[i-1]['velocity'][b]
    return v[:3]+np.cross(v[3:],np.subtract(point,frames[i-1]['com'][b]))
   hits.append(dict(time_s=rows[i]['time_s'],normal_pre_mm_s=1000*float(np.dot(vel(y)-vel(x),norm)),contact_depth_mm=-1000*dist,primitive=floor['primitive'],body_z_span_mm=floor.get('span_mm',[None]*3)[2]))
  return max(hits,key=lambda z:z['contact_depth_mm'],default=None)
 result.update(at_peak=get(j),next_step=get(j+1) if j+1<len(rows) else None,first_normal_contact=next((h for i in range(1,len(rows)) if (h:=get(i))),None))
 return result
def joint(rows,raw,g,anchors,replayed):
 act=next(iter(g['actions'].values()))[0]
 phy=act['physics_joint'];lo,hi=phy['limits'];length=hi-lo
 ov=act['independent_overlap_audit'];peak=ov.get('peak_sample')
 idx=[i for i in range(len(rows)) if i%240%16==0 or i%240==239][peak] if peak is not None else None
 def point(r):return dict(time_s=r['time_s'],position=r['actual'],pct=100*(r['actual']-lo)/length,remaining=r['target']-r['actual'],effort=r['effort'])
 meta=raw['meta'];contacts=raw['contacts'][-len(rows):];out={}
 for phase in dict.fromkeys(r['phase'] for r in rows):
  ids=[i for i,r in enumerate(rows) if r['phase']==phase][-60:]
  stats={'child_support':0,'self':0,'base_support':0}
  for i in ids:
   kinds=set()
   for pair,*_ in contacts[i]:
    labels=[meta['shapes'][str(k)]['body'] for k in pair]
    kinds.add('self' if 'support' not in labels else ('child_support' if anchors['child'] in labels else 'base_support'))
   for key in kinds:stats[key]+=1
  out[phase]=dict(terminal=point(rows[ids[-1]]),tail_motion=float(np.ptp([rows[i]['actual'] for i in ids])),replay_terminal=point(replayed[ids[-1]]),replay_tail_frames_with_contact=stats)
 return dict(unit=phy['unit'],static_imported_travel=length,loaded_travel=min(act['travel_forward'],act['travel_return']),shortfall=length-min(act['travel_forward'],act['travel_return']),peak_overlap_mm=ov.get('max_sampled_material_overlap_mm'),peak_overlap_at=point(rows[idx]) if idx is not None else None,phases=out)
def extract(d):
 items=[dict(dev_index=i+1) for i in range(len(CASES))]
 for c,p,probe,tool,out in tasks(d):
  rec=read(out/'record.json');g=read(p/'gate.json');item=items[CASES.index(c)]
  assert rec['public'] and rec['asset']==g['asset_sha256'] and rec['logger']==digest(E/'state_log.py') and rec['states']==digest(out/'states.json') and rec['csv']==digest(out/'trajectory.csv')
  src=(p/'settle' if probe=='stable' else p/'actions'/(tool or probe)/'run_0')/'trajectory.csv'
  assert digest(src)==rec['source']
  raw=read(out/'states.json');anchors=read(p/'static.json')['anchors'];rows=csvrows(out/'trajectory.csv')
  info=dict(csv_identical=rec['identical'],state_sha=rec['states'])
  if probe=='stable':info.update(k1_mm_s=g['settle']['final_speed_m_s']*1000,replay=settlement(rows,raw,anchors))
  if probe=='joint':info.update(joint(csvrows(src),raw,g,anchors,rows))
  if probe=='tray':
   depth=locked_spec(DIRECTORY/(c+'.json'))[0]['slot_depth_mm']
   info.update(worst_action_index=list(g['actions']).index(tool)+1,depth_mm=depth,k1=[sink(csvrows(p/'actions'/t/'run_0/trajectory.csv'),depth) for t in g['actions']],replay=impact(rows,raw,depth),unloaded_table_settlement_mm=-float(np.median([r['floor_bottom_mm'] for r in csvrows(p/'settle/trajectory.csv')[-60:]])))
  item[probe]=info
 return dict(public_only=True,interpretation='K1 CSV and independent same-input public replay (not K3 score). XYZ world COM; 60-frame tail, drift coherence, FFT and flips are descriptive only. Signed sink relative to nominal floor, positive down. Contacts pre-step relative normal speed (negative closing), most penetrating near-vertical contact; z span equals thickness only on horizontal slab. Static imported travel is nominal; separate 25-pose geometric sweep in offline. Contact coincidence does not prove causal blockage.',items=items)
if __name__=='__main__':write(E/'cache/sample.json',extract(R/'H0'))

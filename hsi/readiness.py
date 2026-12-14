from audit_chain import *
from usd_diff import norm,fingerprint
from synthetic import simulate
check()
evidence=read(E/'pool.json')
prev=ROOT/'exp5_14'
parent=read(prev/'freeze.json')['final']
assert (E/'angular14.py').read_bytes()==(prev/'envelope.py').read_bytes()
assert hashes(H)==hashes(E/'H_base')
data={}
for name,d in zip('AB',(R/'H0',B/'H0')):
 old=prev/d.parent.name/parent
 assert hashes(d)==hashes(H) and read(d/'decision.json')['pool']==digest(E/'pool.json')
 audit_modules(d)
 comparisons={}
 for c in CASES:
  now=read(d/c/'candidate.json')
  a=read(old/c/'candidate.json')
  o=origin(old,c)
  scored=read(o/c/'candidate.json')
  assert digest(now['asset'])==now['sha256']==a['sha256']==digest(a['asset'])
  assert digest(now['raw_usd'])==now['native']
  assert evidence['pairs'][c][int(d.parent==B)]==[digest(now['model']),now['native'],fingerprint(norm(now['asset']))]
  assert norm(now['asset'])==norm(scored['asset'])
  def geo(x):
   obj=read(x/c/'k1/settle/runtime_geometry.json');obj.pop('asset_sha256');return obj
  comparisons[c]=dict(final_sha=a['sha256'],raw_sha=now['native'],scored_sha=scored['sha256'],origin=o.name,canonical_equal=True,runtime_equal=geo(o)==geo(d),gates=[digest(d/c/f'k{i}/gate.json') for i in [1,2,3]])
 data[name]=summary(d);data[name+'_source']=comparisons
 print(name,data[name]['counts'])
assert (R/'H0/physics/response.json').exists()
data['previous']={key:read(prev/'rounds'/parent/'decision.json')[key]['counts'] for key in ('after','afterB')}
data.update(time=time.time(),pool=digest(E/'pool.json'),modules=hashes(H))
if not (E/'ready.json').exists():write(E/'ready.json',data,True)

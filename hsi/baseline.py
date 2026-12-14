from probes import *
from usd_diff import original,norm,fingerprint
from compiler import build
from metrics import summary
check()
prior=ROOT/'exp5_14'
evidence={}
for c in CASES:
 evidence[c]=[]
 for pool in (R,B):
  d=pool/'H0';p=d/c;p.mkdir(exist_ok=True)
  parent=prior/pool.name/read(prior/'freeze.json')['final']
  v=read(parent/c/'candidate.json')
  assert digest(v['model'])==v['program_sha256'] and digest(v['asset'])==v['sha256']
  raw=original(v);a=p/'model_newton.usdc'
  if not (p/'candidate.json').exists():
   notes=build(d,raw,locked_spec(DIRECTORY/(c+'.json'))[0],a)
   print(c,pool.name,notes[:1],flush=True)
   assert not notes
   assert norm(a)==norm(v['asset'])
   a.chmod(0o444)
   write(p/'candidate.json',dict(asset=a,model=v['model'],program_sha256=v['program_sha256'],sha256=digest(a),native=digest(raw),raw_usd=raw,prior=v['sha256'],regenerated=False),True)
  evidence[c].append([v['program_sha256'],digest(raw),fingerprint(norm(a))])
 assert all(x!=y for x,y in zip(*evidence[c]))
if not (E/'pool.json').exists():write(E/'pool.json',dict(verified=time.time(),pairs=evidence,source='5.14 public final A/B'),True)
with ThreadPoolExecutor(4) as pool:list(pool.map(test,[(d,c,i) for i in (1,2,3) for c in CASES for d in (R/'H0',B/'H0')]))
for d in (R/'H0',B/'H0'):
 if not (d/'decision.json').exists():write(d/'decision.json',dict(accepted=True,active=0,updates=[],hashes=hashes(d),pool=digest(E/'pool.json')),True)
 print(d,summary(d)['counts'])

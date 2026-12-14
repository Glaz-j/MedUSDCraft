from base import *
from metrics import compare,summary
Z=E/'H_final'
def closure(directory):
 src=[directory/f for f in FILES]+[E/x for x in ('spec_reader.py','import_probe.py','import_probe.json','probe_import.sh','newton_usd_schema_card.md','schema_probe.sh','schema_sources.sha256','base.py','dryrun.py','test_gate.py','protocol.md','preregistered.sha256','audit_chain.py','chain_audit.json','pool.json','pool.sha256','router.py','offline.py','probes.py','usd_diff.py','guard.sh','blind.py','negative_memory.json','agent.py','metrics.py','green.py','compiler.py','generation.py','author.py','isolated.py','native-codex','feedback.py','freeze.py','env.sh','final_blue.py')]+[ROOT/x for x in ('harness/exp51_overlap.py','harness/exp52_compile.py','harness/exp51_geometry.py','harness/exp51_spec.py','harness/exp51_tools.py','harness/exp52_specs.py','harness/mechanical_gate.py','harness/run_exp52.py','exp5_3/rule.py','exp5_3/audit.py','exp5_3/common.py')]
 src.extend(p for glob in ['R*/physics/*','R*/synthetic.json','R*/agent/result.json','R*/agent/request.json','R*/agent/input.txt','R*/routing.json','R*/dry_*/result.json','R*/pairs.json','R*/usd_diff.json'] for p in R.glob(glob) if p.is_file())
 src.extend([E/'micro_physics_telemetry.json',*R.glob('R*/micro_physics_telemetry.json')])
 src.extend(E/line.split('  ',1)[1] for line in (E/'preregistered.sha256').read_text().splitlines())
 return {str(p.relative_to(ROOT)):digest(p) for p in src}
def sha(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def freeze(d):
 subprocess.run(['sha256sum','--quiet','-c','preregistered.sha256','pool.sha256'],cwd=E,check=True)
 from replay import capture
 from telemetry import extract
 capture(d);capture(peer(d))
 if not (E/'micro_physics_telemetry.json').exists():write(E/'micro_physics_telemetry.json',dict(A=extract(d),B=extract(peer(d))),True)
 check('freeze')
 from audit_chain import chain as audit_all
 write(E/'chain_audit.json',audit_all())
 assert hashes(d)==hashes(H)
 chain=[];p=R/'H0'
 for k in range(1,5):
  for j in range(1,5):
   q=R/f'R{k}A{j}';v=read(q/'decision.json')
   assert v['parent']==p.name and v['before']==summary(p)
   if v['after'] is not None:
    assert summary(q)==v['after'] and summary(peer(q))==v['afterB']
   if v['accepted']:
    assert v['unit'] and v['after'] is not None
    assert [x for x in FILES if (p/x).read_bytes()!=(q/x).read_bytes()]==[v['meta']['module']]
    if v['meta']['module']!=FILES[0]:assert any(read(q/c/'candidate.json')['regenerated'] for c in CASES) or any(read(peer(q)/c/'candidate.json')['regenerated'] for c in CASES)
    p=q
   assert v['hashes']==hashes(p)
   chain.append(dict(trial=q.name,sha256=digest(q/'decision.json'),commit=v.get('commit')))
 assert p==d
 Z.mkdir(exist_ok=True)
 for f in FILES:
  if not (Z/f).exists():shutil.copyfile(H/f,Z/f)
  (H/f).chmod(0o444);(Z/f).chmod(0o444)
 assert hashes(Z)==hashes(d)
 from audit_chain import audit_modules
 audit_modules(Z,CASES)
 files=closure(Z)
 write(E/'freeze.json',dict(time=time.time(),final=d.name,modules=hashes(Z),closure=files,sha256=sha(files),chain=chain,guard=digest(E/'guard/sealed')),True)
 print('FROZEN',sha(files),flush=True)
def seal():
 subprocess.run(['sha256sum','--quiet','-c','preregistered.sha256','pool.sha256'],cwd=E,check=True)
 check()
 cfg=read(E/'freeze.json')
 assert cfg['modules']==hashes(H)==hashes(Z)
 assert cfg['closure']==closure(Z) and cfg['sha256']==sha(cfg['closure'])
 assert cfg['guard']==digest(E/'guard/sealed')
 assert all(digest(R/c['trial']/'decision.json')==c['sha256'] for c in cfg['chain'])
 return cfg

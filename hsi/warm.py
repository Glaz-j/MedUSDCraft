from pathlib import Path
import shutil
A,B=[Path('../exp5_'+x+'/H_final') for x in ['14','15']]
D=Path('H_base')
f='newton_compiler_rules.py';shutil.copyfile(A/f,D/f)
f='author_guidance.md'
(D/f).write_text((A/f).read_text().strip()+'\n\n'+(B/f).read_text().split('\n\n')[-1].strip()+'\n')
f='sim_free_checks.py'
a,b=(k.joinpath(f).read_text() for k in (A,B))
(D/f).write_text(a[:a.index('    for issue')]+b[b.index('    for issue in api.section_issues'):b.index('    envelope = api.envelope')]+a[a.index('    for mesh'):])
for name in ('harness','rounds/H0','setB/H0'):
 for p in D.iterdir():
  t=Path(name)/p.name;t.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(p,t)
  if name!='harness':t.chmod(0o444)
  p.chmod(0o444)

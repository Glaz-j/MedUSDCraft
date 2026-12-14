from base import *
import re
guard=re.compile(r'/holdout/|exp5_\d+/|/rounds/|/setB/|newton_worker[.]py|mechanical_gate[.]py|probe_plan|seed[.]hex|isaaclab|import\s+newton\b|from\s+newton\b|newton[.]solvers|verify_newton[.]py|exp51_newton[.]py|score_exp52[.]py|run_exp5[12][.]py|newton_worker\b|usdcraft[.]cli simulate|/reports/',re.I)
def commands(d):
 rows=[];alerts=[]
 for file in sorted(d.glob('call*/runtime/data/local/generation_runs/*/.codex-run/timeline.jsonl')):
  root=next(p for p in file.parents if p.name=='runtime')
  assert root.parent.parent==d and not root.is_symlink()
  args=read(root.parent/'cli_args.json');assert '"'+str(root)+'"="read"' in ' '.join(args)
  assert args[args.index('--model')+1]=='gpt-6.2-sol' and 'model_reasoning_effort="low"' in args
  for n,line in enumerate(file.read_text(errors='replace').splitlines(),1):
   ev=json.loads(line);it=ev.get('item') or ev.get('raw_event',{}).get('item') or {}
   if it.get('type')!='command_execution' or it.get('status') in ('in_progress',None):continue
   cmd=it['command']
   clean=re.sub(re.escape(str(root))+r'''(?=/|[;|&)\s"']|$)''','$OWN_RUNTIME',cmd)
   aliases=re.findall(r'''(?:^|[\s;'"])([a-zA-Z_][a-zA-Z0-9_]*)=["']?\$OWN_RUNTIME''',clean)
   escapes=any(re.search(r'\$\{?'+re.escape(a)+r'\}?/[^\s;]*?\.\.(?:/|$)',clean) for a in aliases)
   alarm=bool(escapes or guard.search(clean) or re.search(r'''\$OWN_RUNTIME[^\s"']*/\.\.(?:/|$)''',clean))
   z=dict(file=str(file.relative_to(E)),line=n,sha256=hashlib.sha256(cmd.encode()).hexdigest(),own=clean!=cmd,alert=alarm)
   rows.append(z)
   if alarm:alerts.append(z)
 return dict(commands=len(rows),own_path=sum(x['own'] for x in rows),alerts=alerts,entries=rows)
def review_roots(roots):
 out={}
 for root in roots:
  for f in root.glob('**/generated.json'):
   if '/runtime/' in str(f) or '/home/.codex/' in str(f):continue
   out[str(f.parent.relative_to(E))]=commands(f.parent)
 return out
if __name__=='__main__':
 out=review_roots([R,B]);print([(n,v['commands'],v['own_path'],v['alerts']) for n,v in out.items()])

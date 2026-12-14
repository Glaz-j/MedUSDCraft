from base import *
from compiler import module,validate
from metrics import summary,compare,origin
from usd_diff import diff
from green import negative,scope,unit,mode
from router import route
import ast,re
def audit_modules(d,ids=()):
 result={}
 for i,f in enumerate(FILES+['newton_usd_schema_card.md']):
  path=(E if i==3 else d)/f
  s=path.read_text();validate(s)
  hits=[c for c in [*CASES,*ids,'case_id'] if c.lower() in s.lower()]
  assert not hits,hits
  nodes=0
  if i<2:
   module(d,i)
   for n in ast.walk(ast.parse(s)):
    nodes+=1
    if isinstance(n,ast.Constant) and isinstance(n.value,str):
     assert not re.search(r'/Asset/|/Joints/|/World/|/Links/|[.]usd[caz]?\b',n.value,re.I)
  result[f]=dict(sha256=digest(path),ast_nodes=nodes,identities=hits,source_lines=len(s.splitlines()))
 return result
def chain():
 prev=R/'H0';n=0;memory=[];hist=[];pairs=0;cached=0;rebuild=[];total=0
 comparisons={}
 for k in range(1,5):
  for j in range(1,5):
   q=R/f'R{k}A{j}';v=read(q/'decision.json')
   req=read(q/'agent/request.json');data=(q/'agent/input.txt').read_text()
   assert req['model']=='gpt-6.2-sol' and req['reasoning']=='medium' and digest(q/'agent/input.txt')==req['input']
   card=E/'newton_usd_schema_card.md'
   from telemetry import extract
   log=q/'micro_physics_telemetry.json'
   assert dict(A=extract(prev),B=extract(peer(prev)))==read(log) and json.dumps(read(log),ensure_ascii=False) in data and digest(log)==read(q/'routing.json')['telemetry_sha']
   assert data.startswith(card.read_text()) and read(q/'routing.json')['schema_card']==digest(card)
   assert json.dumps(memory,ensure_ascii=False) in data
   assert read(q/'routing.json')['route']==route(summary(prev),k,j,hist,summary(peer(prev)))
   assert read(q/'routing.json')['memory_sha']==hashlib.sha256((json.dumps(memory,ensure_ascii=False,indent=2)+'\n').encode()).hexdigest()
   r=read(q/'agent/result.json')
   assert v['meta']=={key:value for key,value in r.items() if key!='replacement'}
   assert v['beforeB']==summary(peer(prev)) and v['before']==summary(prev) and v['parent']==prev.name
   if r['module']!=FILES[2]:
    dry=read(q/'dry_run.json');i=dry['repairs']
    assert 0<=i<=2 and dry['sha256']==[digest(q/f'dry_{dry_idx}/result.json') for dry_idx in range(i+1)]
    for repair_index in range(1,i+1):
     loc=q/f'dry_{repair_index}/repair';rep=read(loc/'request.json')
     assert (loc/'input.txt').read_text().find(card.read_text())>=0
     assert rep['model']=='gpt-6.2-sol' and rep['reasoning']=='medium' and rep['input']==digest(loc/'input.txt')
     assert not read(q/f'dry_{repair_index-1}/result.json')['ok']
     r=dict(r,replacement=read(loc/'result.json')['replacement'])
    out=read(q/f'dry_{i}/result.json')
    assert out['ok']==dry['ok']
    if out['ok']:
     assert hashes(q)==out['modules'] and set(out['dev'])==set(CASES)
     assert all(out['dev'][c]['source']==read(prev/c/'candidate.json')['sha256'] for c in CASES)
     assert all(out['second'][c]['source']==read(peer(prev)/c/'candidate.json')['sha256'] for c in CASES)
     assert max(vv['elapsed_s'] for col in ['dev','second'] for vv in out[col].values() if not vv.get("reused"))<=3.
     assert len(out['boundary'])==8
    else:assert not v['unit'] and not (q/'usd_diff.json').exists()
   if v['unit']:
    total+=1
    unit(q,prev,r,v['before'])
    from paired import decide
    assert hashes(q)==hashes(peer(q))
    for x,y,key,attr in [(prev,q,'changed','after'),(peer(prev),peer(q),'changedB','afterB')]:
     diffs={c:diff(x,y,c) for c in CASES}
     assert diffs==read(y/'usd_diff.json')
     changed=[c for c in CASES if diffs[c]['changed']]
     assert changed==v[key] and summary(y)==v[attr]
     for c in CASES:
      src=read(y/c/'candidate.json')
      assert digest(src['asset'])==src['sha256'] and digest(src['model'])==src['program_sha256']
      action=mode(y,c,r,locked_spec(DIRECTORY/(c+'.json'))[0])
      if action in ('fresh','repair'):assert src['regenerated']
      if action=='reuse':
       from usd_diff import lineage
       assert c not in changed and not src['regenerated'] and src['asset']==read(x/c/'candidate.json')['asset']
       assert lineage(x,c)==read(y/c/'reuse.json')==src['reuse']
       assert set(z.name for z in (y/c).iterdir())=={'reuse.json','candidate.json','cache.json'}
      if src['regenerated']:
       assert (src['author'],src['reasoning'])==('gpt-6.2-sol','low')
       rebuild.append((y.parent.name,q.name,c))
      if c in changed:
       obj=read(y/'pairs.json')[c];assert [row['index'] for row in obj]==[1,2,3]
       for row in obj:
        for side,base in [('before',origin(x,c)),('after',y)]:
         path=base/c/f"k{row['index']}/gate.json"
         assert E/row[side]['path']==path and digest(path)==row[side]['sha256']
        pairs+=1
      else:
       assert not list((y/c).glob('k*/gate.json')) and origin(y,c)==origin(x,c)
       cached+=1
    if k<=2:
     from synthetic import cert
     assert cert(q,prev)==v["synthetic"]
    calc=decide(v['before'],v['beforeB'],v['after'],v['afterB'],r,v['changed'],v['changedB'],read(q/'routing.json')['route']['mechanism'],v.get('synthetic'))
    assert all(v[key]==x for key,x in calc.items())
    comparisons[q.name]=[v['changed'],v['changedB']]
   else:
    assert not v['accepted']
    if 'unverifiable' in v:
     assert all(digest(E/item[side]['path'])==item[side]['sha256'] for y in (q,peer(q)) for lst in read(y/'pairs.json').values() for item in lst for side in ('before','after'))
   if v['accepted']:
    n+=1
    code=hashlib.sha256(json.dumps(dict(parent=hashes(prev),update=hashes(q),round=k,slot=j,source=r['failure']),sort_keys=True).encode()).hexdigest()
    assert v['commit']==f'v{n:02d}-{code[:10]}' and v['commit_sha256']==code and (v['changed'] or v['changedB'] or v.get('synthetic',{}).get('changed'))
    prev=q
   else:memory.append(negative(q,v))
   hist.append(dict(v,route=read(q/'routing.json')['route']))
   assert v['hashes']==hashes(prev)
 assert hashes(prev)==hashes(H) and memory==read(E/'negative_memory.json')
 return dict(commits=n,proposals=len(hist),paired_replicates=pairs,cache_hits=cached,full_diffs=total,reauthored=rebuild,changes=comparisons,final_audit=audit_modules(prev))

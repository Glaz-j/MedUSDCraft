from final_blue import *
import score,score_exp52
from concurrent.futures import ThreadPoolExecutor
OUT=E/'holdout'
score.OUT=OUT
def verify():
 seal();book=read(E/'candidates.json')
 assert book['freeze']==digest(E/'freeze.json') and book['time']>=start['time']
 assert book['sha256']==sha(book['assets']) and len(book['assets'])==18
 for item in cases:
  v=book['assets'][item['case_id']]
  assert digest(v['asset'])==v['sha256'] and digest(v['model'])==v['program_sha256']
  assert dependency_hashes(Path(v['asset']))==(v['deps'],[])
 return book['assets']
def plans():
 p2=ROOT/'exp5_2/holdout';p3=ROOT/'exp5_3/holdout'
 dev=read(p2/'probe_plan.json');test=read(p3/'probe_plan.json')['trials']
 ds=bytes.fromhex((p2/'seed.hex').read_text().strip());ts=bytes.fromhex((p3/'seed.hex').read_text().strip())
 assert {c:score_exp52.create_trials(c,ds) for c in CASES}==dev
 assert {c['case_id']:score.plan(read(ROOT/c['spec_path']),ts) for c in cases if c['split']=='Test'}==test
 return dev,test
def main():
 assets=verify()
 tag=E/'blind_lock.json'
 if not tag.exists():write(tag,dict(time=time.time(),book=digest(E/'candidates.json'),script=digest(Path(__file__))),True)
 assert read(tag)['book']==digest(E/'candidates.json') and read(tag)['script']==digest(Path(__file__))
 dev,test=plans()
 print('PROBE PLANS VERIFIED',time.ctime(),flush=True)
 def one(item):
  cid=item['case_id'];p=OUT/'ours'/cid;v=assets[cid]
  print('score',cid,time.ctime(),flush=True)
  assert digest(v['asset'])==v['sha256']
  if item['split']=='Dev':
   original=item['original_case_id']
   if not (p/'gate.json').exists():run(Path(v['asset']),DIRECTORY/(original+'.json'),p,holdout=dev[original],previews=False,jobs=1)
   g=read(p/'gate.json')
  else:g=score.score('ours',cid,v,test[cid],1)
  assert g['asset_sha256']==v['sha256'] and g['spec_sha256']==v['spec_sha256']
  assert len(g['trajectory_pass'])==3 and all(len(rs)==3 for rs in g['actions'].values())
  print('done',cid,g['stable'],g['spec_valid'],g['trajectory_pass'],g['passed'],flush=True)
 with ThreadPoolExecutor(5) as pool:list(pool.map(one,cases))
 verify();check('post')
 write(E/'complete.json',dict(time=time.time(),book=digest(E/'candidates.json'),scores={c:digest(OUT/'ours'/c/'gate.json') for c in assets},plans_verified=True),True)
if __name__=='__main__':main()

from freeze import *
from generation import generate
from spec_reader import normalize
from concurrent.futures import ThreadPoolExecutor,as_completed
# One native launch per Dev or Test. Fail closed before a second invocation.
import generation
launch_once=generation.launch
def unique(job,*args,**kwargs):
 assert job.name=='call1' and not (job/'cli_args.json').exists()
 return launch_once(job,*args,**kwargs)
generation.launch=unique
start=seal()
sys.path.insert(0,str(ROOT/'exp5_3'))
import common
from freeze_assets import dependency_hashes
cases=common.manifest()['cases']
def one(item):
 seal()
 cid=item['case_id'];sp=common.case_spec(cid)[0];loc=E/'generation'/cid
 print('start',time.ctime(),cid,flush=True)
 normalized=normalize(sp)
 record=dict(source=digest(ROOT/item['spec_path']),normalized=sha(normalized),added={k:v for k,v in normalized.items() if k not in sp},reader=digest(E/'spec_reader.py'))
 assert record['source']==item['spec_sha256']
 if not (loc/'schema.json').exists():write(loc/'schema.json',record,True)
 assert read(loc/'schema.json')==record
 r=generate(Z,loc,normalized,item['split']=='Test')
 assert r['modules']==start['modules'] and digest(r['asset'])==r['sha256']
 return r
def lock():
 seal()
 assert len(cases)==18 and sum(c['split']=='Test' for c in cases)==12
 records={}
 for item in cases:
  cid=item['case_id'];p=E/'generation'/cid
  v=read(p/'generated.json')
  assert len(v['attempts'])==1 and v['checks']<=6
  assert v['compiled'] and digest(v['asset'])==v['sha256'] and digest(v['model'])==v['program_sha256']
  assert v['modules']==hashes(Z) and v['author']=='gpt-6.2-sol' and v['reasoning']=='low'
  assert read(p/'start.json')['time']>=start['time']
  deps,unresolved=dependency_hashes(Path(v['asset']))
  assert not unresolved,(cid,unresolved)
  records[cid]=dict(v,deps=deps,spec_sha256=item['spec_sha256'],split=item['split'])
 check('lock')
 write(E/'candidates.json',dict(time=time.time(),freeze=digest(E/'freeze.json'),assets=records,sha256=sha(records)),True)
 print('18 LOCKED',sha(records),flush=True)
if __name__=='__main__':
 failures=[]
 with ThreadPoolExecutor(max_workers=5) as pool:
  tasks={pool.submit(one,c):c['case_id'] for c in cases}
  for result in as_completed(tasks):
   try:result.result()
   except Exception as exc:
    import traceback
    traceback.print_exc();failures.append([tasks[result],str(exc)[:550]])
 if failures:write(E/'generation_failures.json',failures);raise RuntimeError(failures)
 if not (E/'candidates.json').exists():lock()

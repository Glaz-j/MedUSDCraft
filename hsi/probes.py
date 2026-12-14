from base import *
from concurrent.futures import ThreadPoolExecutor
def test(task):
 d,c,i=task
 v=read(d/c/'candidate.json');a=Path(v['asset']);assert digest(a)==v['sha256']
 out=d/c/f'k{i}'
 if not (out/'gate.json').exists():
  print(time.ctime(),d.name,c,i,'start',flush=True)
  run(a,DIRECTORY/(c+'.json'),out,previews=i==1,jobs=1)
 g=read(out/'gate.json')
 print(time.ctime(),d.name,c,i,g.get('passed'),set(x.get('code') for x in g['issues']),flush=True)
 assert g['mode']=='public' and g['asset_sha256']==v['sha256'] and g['spec_sha256']==digest(DIRECTORY/(c+'.json'))
 return g
def batch(d,cs):
 if cs:
  with ThreadPoolExecutor(4) as pool:list(pool.map(test,[(d,c,i) for i in (1,2,3) for c in cs]))

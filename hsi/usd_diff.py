from base import *
from pxr import Usd
import re,difflib
def norm(path):
 path=Path(path).resolve()
 st=Usd.Stage.Open(str(path))
 assert st and len(st.GetUsedLayers())==2, 'expected self contained flattened asset'
 layer=st.Flatten(False)
 if layer.documentation.startswith("Generated from Composed Stage of root layer "):layer.pseudoRoot.ClearInfo("documentation")
 s=layer.ExportToString()
 s=re.sub(r'(?m)^\s*doc = "Generated from Composed Stage of root layer [^"\n]*"\s*$', '',s)
 s=re.sub(r'(?m)^\s*#usda 1.0', '#usda 1.0',s)
 def resolve(m):
  f=(path.parent/m[1]).resolve()
  assert f.is_file(),str(f)
  return '@sha256:'+digest(f)+'@'
 s=re.sub(r'@([^@\n]+)@',resolve,s)
 return s
def fingerprint(s):return hashlib.sha256(s.encode()).hexdigest()
def diff(d,q,c):
 old,new=[norm(read(p/c/'candidate.json')['asset']) for p in (d,q)]
 a,b=fingerprint(old),fingerprint(new)
 changes=[x[:180] for x in difflib.unified_diff(old.splitlines(),new.splitlines(),n=0) if x.startswith(('+','-'))][2:] if a!=b else []
 u,v=[meshes(read(p/c/'candidate.json')['asset']) for p in (d,q)]
 return dict(mesh_before=u,mesh_after=v,vertex_changed=u['vertex_sha256']!=v['vertex_sha256'],triangle_changed=u['triangle_sha256']!=v['triangle_sha256'],before=a,after=b,changed=a!=b,lines=len(changes),sample=changes[:8])

def meshes(path):
 from pxr import UsdGeom
 import numpy as np
 p=Path(path);stage=Usd.Stage.Open(str(p))
 vertices=hashlib.sha256();triangles=hashlib.sha256();nv=nt=0
 for g in sorted((v for v in stage.Traverse() if v.IsA(UsdGeom.Mesh)),key=lambda v:str(v.GetPath())):
  m=UsdGeom.Mesh(g);name=str(g.GetPath()).encode()+b'\0'
  x=np.asarray(m.GetPointsAttr().Get(),dtype='<f4')
  i=np.asarray(m.GetFaceVertexIndicesAttr().Get(),dtype='<i8')
  k=np.asarray(m.GetFaceVertexCountsAttr().Get(),dtype='<i8')
  assert sum(k)==len(i) and min(k)>=3
  if np.all(k==3):tri=i.reshape(-1,3)
  else:tri=np.array([(i[a],i[b],i[b+1]) for a,n in zip(np.cumsum(k)-k,k) for b in range(a+1,a+n-1)],dtype='<i8')
  vertices.update(name+x.tobytes());triangles.update(name+tri.tobytes())
  nv+=len(x);nt+=len(tri)
 return dict(vertex_sha256=vertices.hexdigest(),triangle_sha256=triangles.hexdigest(),vertices=nv,triangles=nt)
def original(v):
 asset=Path(v['asset'])
 if 'raw_usd' in v:raw=Path(v['raw_usd'])
 elif (asset.parent/'build').exists():
  raw,=list((asset.parent/'build').rglob('model_newton.usdc'))
 else:raw=Path(read(v['author_output'])['workspace_dir'])/'build/isaac/model_newton.usdc'
 assert digest(raw)==read(asset.parent/'unit.json')['source']
 return raw
def lineage(d,c):
 from metrics import origin
 v=read(d/c/'candidate.json');p=origin(d,c)
 assert digest(v['asset'])==v['sha256'] and digest(v['model'])==v['program_sha256']
 assert fingerprint(norm(v['asset']))==fingerprint(norm(read(p/c/'candidate.json')['asset']))
 out=[]
 for i in range(1,4):
  path=p/c/f'k{i}/gate.json';g=read(path)
  assert g['asset_sha256']==read(p/c/'candidate.json')['sha256'] and g['spec_sha256']==digest(DIRECTORY/(c+'.json')) and g['mode']=='public'
  out.append(digest(path))
 return dict(parent=d.name,origin=p.name,asset=v['sha256'],script=v['program_sha256'],gates=out)

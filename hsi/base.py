import sys,os,subprocess,time,json,shutil,hashlib
from pathlib import Path
E=Path(__file__).resolve().parent
ROOT=E.parent
H=E/'harness'
sys.path.insert(0,str(ROOT/'harness'))
from run_exp51 import CASES,USD_PY
from run_exp52 import source,sdk_compile,compact_public
from exp52_specs import digest,locked_spec,DIRECTORY
from mechanical_gate import run
R=E/'rounds'
FILES=['newton_compiler_rules.py','sim_free_checks.py','author_guidance.md']
def read(p): return json.loads(Path(p).read_text())
def write(p,x,lock=False):
 p=Path(p);p.parent.mkdir(exist_ok=True,parents=True)
 if p.exists() and p.stat().st_mode&0o222==0: raise FileExistsError(str(p))
 q=p.with_name(p.name+'.tmp');q.write_text(json.dumps(x,ensure_ascii=False,indent=2,allow_nan=False,default=str)+'\n');q.replace(p)
 if lock:p.chmod(0o444)
def check(tag='fast'):subprocess.run(['bash',E/'guard.sh',tag],check=True,cwd=ROOT)
def hashes(d):return {f:digest(d/f) for f in FILES}
B=E/'setB'
def peer(d):return B/d.name

from base import *
UP=ROOT.parent/'USDCraft'
COMMIT='8522224eb333df7752bd7b8fe291720e3e54e467'
def runtime(d):
 if (d/'.source_commit').exists():
  assert (d/'.source_commit').read_text()==COMMIT
  return
 d.mkdir(exist_ok=True,parents=True)
 assert subprocess.check_output(['git','-C',UP,'rev-parse','HEAD'],text=True).strip()==COMMIT
 with subprocess.Popen(['git','-C',UP,'archive','--format=tar',COMMIT],stdout=subprocess.PIPE) as arc:
  subprocess.run(['tar','-xf','-','-C',d],stdin=arc.stdout,check=True)
  assert arc.wait()==0
 shutil.copytree(UP/'viewer/web/dist',d/'viewer/web/dist',dirs_exist_ok=True)
 (d/'.source_commit').write_text(COMMIT)

from isolated import *
def launch(job,repo,argv,**kw):
 home=job/'home';auth=Path.home()/'.codex/auth.json'
 code=home/'.codex';tmp=E/"t"/hashlib.sha256(str(job).encode()).hexdigest()[:7]
 for p in (code,tmp):p.mkdir(parents=True,exist_ok=True)
 if not (code/'auth.json').is_symlink():(code/'auth.json').symlink_to(auth)
 cli=Path.home()/'.local/opt/codex-0.177.0'
 env=dict(JOB=str(job),HOME=str(home),CODEX_HOME=str(code),AUTH_FILE=str(auth),CLI=str(cli),PATH=f'{cli}/bin:{USD_PY.parent}:/usr/bin:/bin',LANG='C.UTF-8',PYTHONPATH=str(repo),PYTHONDONTWRITEBYTECODE='1',XDG_CACHE_HOME=str(home/'.cache'),TMPDIR=str(tmp),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',**{k:os.environ[k] for k in ('HTTP_PROXY','HTTPS_PROXY','NO_PROXY','VIRTUAL_ENV','PLAYWRIGHT_BROWSERS_PATH')})
 env['USDCRAFT_CODEX_BIN']=str(E/'native-codex')
 return subprocess.run(argv,env=env,cwd=repo,**kw)

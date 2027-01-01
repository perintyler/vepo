import sys,os,time,json,shutil,tempfile,subprocess
from pathlib import Path
D=Path(__file__).resolve().parent
for task in sys.argv[1:]:
 base=D/'cases'/task
 for engine in ['plain','vepo']:
  with tempfile.TemporaryDirectory() as t:
   root=Path(t)
   shutil.copytree(base/'public',root,dirs_exist_ok=True)
   shutil.copyfile(D/'trial.py',root/'trial.py')
   (root/'.trial').mkdir()
   (root/'.trial/settings.json').write_text(json.dumps(dict(origin=time.time(),target=json.loads((base/'task.json').read_text())['target'],cli=str(D/'bin/vepo'),engine=engine)))
   for args in [['--setup'],[str(base/'gold'/json.loads((base/'task.json').read_text())['target'] if (base/'gold').is_dir() else base/'gold')]]:
    r=subprocess.run(['python3','trial.py',*args],cwd=root,capture_output=True,text=True)
    if r.returncode: print(r.stderr[-670:]);sys.exit(1)
   print(task,engine,r.stdout[:300],flush=True)
   assert json.loads(r.stdout)['verdict']=='pass'

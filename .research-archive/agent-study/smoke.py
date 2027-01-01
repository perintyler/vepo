"""Exercise the four subsets of two independently safe resource changes."""
from pathlib import Path
import os, subprocess as sp, tempfile, json, time, hashlib
lab=Path(__file__).resolve().parent
tool=lab/'bin/vepo'
run=Path(tempfile.mkdtemp(prefix='control-',dir=lab/'runs'))
repo=run/'repo'
repo.mkdir()
env={k:v for k,v in os.environ.items() if not k.startswith(('VEPO_', 'GIT_'))}
env.update(VEPO_TRACE_LOG=str(lab/'telemetry/vepo.jsonl'),VEPO_DATA_DIR=str(run/'store'),VEPO_SKELETON_DIR=str(run/'slots'))
def call(*args):return sp.check_output(args,cwd=repo,env=env,text=True).strip()
call('git','init','-q')
(repo/'a').write_text('2');(repo/'b').write_text('2')
(repo/'capacity.py').write_text('from pathlib import Path\nraise SystemExit(int(sum(int(Path(f).read_text()) for f in "ab")>6))\n')
call('git','add','.')
base=call('git','-c','user.name=fixture','-c','user.email=fixture@invalid','commit-tree',call('git','write-tree'),'-m','base')
call('git','update-ref','HEAD',base)
call(tool,'init')
for name in 'ab':
    call(tool,'new',name)
    call(tool,'edit',name,name,'--replace','2','--with','4')
start=time.monotonic()
result=json.loads(call(tool,'experiment','a','b','--jobs','2','--budget','4','--','python3','-IB','capacity.py'))
(run/'experiment.json').write_text(json.dumps(result,indent=2))
elapsed=time.monotonic()-start
(run/'run.json').write_text(json.dumps(dict(base=base,binary=hashlib.sha256(tool.read_bytes()).hexdigest(),elapsed_s=round(elapsed,3),expected_failure_masks=[3]),indent=2))
print(run,list(result))

assert result['untested_subsets']==0 and len(result['rows'])==4
assert {row['mask']:row['check']['outcome'] for row in result['rows']} == {0:'pass',1:'pass',2:'pass',3:'fail'}

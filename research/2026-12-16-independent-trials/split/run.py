"""Serial validation, run in an isolated remote directory after sourcing env.sh."""
import os, re, subprocess, sys, json, signal, shlex
from prepare import prepare, base, inputs
from pathlib import Path

def test(label, args, filters=''):
    path=base/'logs'/(case+'-'+label+'.log')
    cmd=['cargo','test','--locked','--offline','--no-fail-fast']+args.split()+['--','--test-threads=2']+filters.split()
    print('START',path.name,shlex.join(cmd),flush=True)
    with path.open('x') as out:
        proc=subprocess.Popen(cmd,stdout=out,stderr=subprocess.STDOUT,cwd=root,env=env,start_new_session=True)
        try:
            status=proc.wait(timeout=480)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid,signal.SIGKILL)
            proc.wait()
            status='TIMEOUT'
    content=path.read_text(errors='replace')
    print('RESULT',path.name,status,re.findall(r'test result: .*',content),flush=True)

def changed():
    test('changed','-p vepo-cli --test e2e --test qa_pipelines','phase3b_mcp phase4_per_specifier v1_interface_switch review_07_all_five qa_queue_strict')
def rebase():
    test('rebase','-p vepo-cli --test e2e --test qa_pipelines --test status_base_relation --test workspace_switch --test local_file_safety','rebase')
for request in sys.argv[1:]:
    case,_,action=request.partition(':')
    assert case in json.loads((base/'trees.json').read_text())
    root=prepare(case)
    env=os.environ.copy()
    for key,folder in [('HOME','h'),('TMPDIR','t'),('VEPO_DATA_DIR','d'),('VEPO_SKELETON_DIR','s'),('VEPO_INDEX_DIR','i')]:
        loc=base/(folder+'-'+case)
        loc.mkdir(exist_ok=True)
        env[key]=str(loc)
    if action=='compat':
        test('compat','-p vepo-cli --test check_cmd --test capture_off_isolation')
        assert inputs(root)==json.loads((base/'trees.json').read_text())[case]['sources']
        print('FINISHED',request,flush=True)
        continue
    if case=='P':
        test('compose','-p vepo-core -p vepo-direct --lib','compos')
    if case in ('W','T','noLock','full'):
        test('race','-p vepo-cli --test publication_race', 'workspace_publication::switch_keeps_outgoing_bytes_after_gc' if case=='T' else '')
    if case in ('F','V','R','full','early','noP','solo','oldRebase'):
        test('boundary','-p vepo-cli --test verification_boundary')
    if case in ('F','V','full'): changed()
    if case in ('R','early','full','solo'): rebase()
    if case in ('V','full'): test('project','-p vepo-project --lib')
    if case=='full': test('compose','-p vepo-core -p vepo-direct --lib','compos')
    assert inputs(root)==json.loads((base/'trees.json').read_text())[case]['sources']
    print('FINISHED',case,flush=True)

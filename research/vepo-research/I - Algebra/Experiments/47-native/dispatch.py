import json,subprocess,os,sys
from pathlib import Path
from datetime import datetime,timezone
from time import monotonic
folder=Path(__file__).parent
out=folder.parents[1]/'Outbox'
saved=json.loads((folder/'grantsync.json').read_text())
head='13913b00c2c9492037253187c1b8052daef1c332a374f0800da8b74766980f1c'
assert saved['delta_id']==head and saved['slot_index']==19 and saved['lifted']==0 and Path(saved['path'])==Path.cwd()
assert not json.loads((folder/'headroom.json').read_text())['advisories']
assert (folder/'ancestry.rs').read_bytes()==Path('crates/vepo-core/src/store/ancestry.rs').read_bytes()
def post(stage,message):
    ts=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    with (out/f'{ts}-47-{stage}.md').open('x') as f:
        print(f'{ts} Algebra 47-native {head} Slot 19. {message}',file=f)
    print(stage,message,flush=True)
deadline=monotonic()+895
os.environ.update(CARGO_BUILD_JOBS='2',CARGO_PROFILE_TEST_DEBUG='0',CARGO_PROFILE_DEV_DEBUG='0',CARGO_INCREMENTAL='0',RUST_TEST_THREADS='1',CHECK_CHANGED_FILES='crates/vepo-core/src/store/ancestry.rs')
post('start','Local window started for configured ancestry check, two workers, one test thread, sequential standalone pinned replay. Fifteen minute cap.')
status={}
try:
    for name,cmd in [('configured',['vepo','check',head,'--','store::ancestry::','--test-threads=1']),('replay',[sys.executable,'-B',str(folder/'replay.py')])]:
        with (folder/(name+'.txt')).open('x') as dest:
            p=subprocess.Popen(cmd,stdout=dest,stderr=subprocess.STDOUT,start_new_session=True)
            try:
                status[name]=p.wait(timeout=max(0,deadline-monotonic()))
            except subprocess.TimeoutExpired:
                os.killpg(p.pid,9)
                p.wait()
                status[name]='timeout'
            (folder/(name+'.exit')).write_text(str(status[name])+'\n')
            print(name,status[name],flush=True)
finally:
    post('exit',f'Local window released. Configured ancestry and standalone replay exit codes {status}. Detailed selection receipt follows.')

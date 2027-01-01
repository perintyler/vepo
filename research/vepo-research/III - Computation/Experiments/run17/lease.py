from pathlib import Path
import os,sys,time,subprocess as sp,signal,datetime
p=Path(__file__).resolve().parent
out=p.parent.parent/'Outbox'
def post(tag,msg):
 dt=datetime.datetime.now(datetime.UTC)
 path=out/(dt.strftime('%Y%m%dT%H%M%SZ')+'-lease17-'+tag+'.md')
 s=f'{dt.isoformat()} local af842496d6e3f42bd5aec0c8e03f635dc67f167ee1abfcd63d221ae453d3e714 {msg}'
 print(s,flush=True)
 with path.open('x') as f:print(s,file=f)
def size():return int(sp.check_output(['du','-sk','.']).split()[0])
assert Path.cwd().name=='exact17.noindex'
sp.run(['shasum','-a','256','-c',str(p/'fixture.sha')],check=True,stdout=sp.DEVNULL)
Path('tmp').mkdir()
os.environ.update(TMPDIR=str(Path('tmp').resolve()),CARGO_TARGET_DIR=str(Path('target').resolve()),CARGO_NET_OFFLINE='true',CARGO_BUILD_JOBS='2',CARGO_PROFILE_DEV_DEBUG='0',CARGO_PROFILE_TEST_DEBUG='0',CARGO_INCREMENTAL='0',RUST_TEST_THREADS='1',GIT_CEILING_DIRECTORIES=str(Path.cwd().parent))
cmd=['nice','-n','15','cargo','test','--offline','--locked','-p','vepo-cli','--test','capture_off_isolation','--','--exact','capture_on_leased_runs_still_save','lease_capture_preserves_nonzero_exit_and_saves_writes','lease_capture_requires_the_same_slot_at_both_boundaries','--test-threads=1']
start=time.monotonic()
with (p/'lease.log').open('x') as log:
 print(cmd,file=log,flush=True)
 job=sp.Popen(cmd,start_new_session=True,stdout=log,stderr=sp.STDOUT)
 post('start',f'PID {job.pid} targeted three exact lease tests, two jobs offline. 214 source hashes verified. Temporary private CLI build has no Git metadata. Six minutes and 3 GiB cap.')
 while job.poll() is None:
  if size()>2550*1024 or time.monotonic()-start>342:
   os.killpg(job.pid,signal.SIGKILL)
   job.wait()
   break
  time.sleep(2)
tail=(p/'lease.log').read_text().splitlines()
receipt=next((x for x in reversed(tail) if 'test result:' in x),'no test summary')
print(*tail[-12:],sep='\n')
post('terminal',f'PID {job.pid} terminal {job.returncode}, {receipt}. Disk {size()} KiB. No running build, cleanup next.')
sys.exit(job.returncode)

import os,signal,subprocess as sp,time,sys
from pathlib import Path
def size():
    return int(sp.check_output(['du','-sk','.']).split()[0])
def run():
    start=time.monotonic()
    print("pid",os.getpid(),flush=True)
    for args in [['rustc','--version'],['cargo','--version'],['git','--version'],['shasum','-a','256','-c','source.sha']]:
        sp.run(args,check=True)
    os.environ.update(CARGO_BUILD_JOBS='2',CARGO_INCREMENTAL='0',CARGO_PROFILE_TEST_DEBUG='0',CARGO_PROFILE_DEV_DEBUG='0',RUST_TEST_THREADS='1',TMPDIR=str(Path('tmp').resolve()),CARGO_TARGET_DIR=str(Path('target').resolve()),CARGO_NET_OFFLINE='true')
    commands=[['cargo','test','--offline','--locked','--lib','-p',crate,selector,'--','--nocapture'] for crate,selector in [('vepo-project','syntax::'),('vepo-direct','source::objects'),('vepo-core','cas::'),('vepo-core','store::drafts'),('vepo-lift','tests::')]]
    if sp.run(['cargo','clippy','--version']).returncode==0:
        commands.append(['cargo','clippy','--offline','--locked','--lib','--tests','-p','vepo-project','--no-deps'])
    for cmd in commands:
        print(cmd,flush=True)
        p=sp.Popen(cmd,start_new_session=True)
        while p.poll() is None:
            if (time.monotonic()-start>710 or size()>4*1024*1024 or Path('run.log').stat().st_size>1024*1024 or Path('STOP').exists()):
                os.killpg(p.pid,signal.SIGKILL)
                p.wait()
                return 124
            time.sleep(3)
        if p.returncode: return p.returncode
    return 0
try:
    status=run()
except Exception:
    Path('DONE').write_text('failed')
    raise
print('disk_kib',size(),'exit',status,flush=True)
Path('DONE').write_text(str(status))
sys.exit(status)

import subprocess,os,time,signal,pathlib
from pathlib import Path
os.umask(0o077)
root=Path.cwd()
(root/'runner.pid').write_text(str(os.getpid()))
os.environ.update(PATH=str(Path.home()/'.cargo/bin')+':'+os.environ['PATH'],CARGO_PROFILE_TEST_DEBUG='0',CARGO_INCREMENTAL='0',RUST_TEST_THREADS='2',TMPDIR=str(root/'tmp')+'/',VEPO_SLOT_POOL=str(root/'pool'))
(root/'tmp').mkdir()
(root/'source').mkdir()
os.chdir('source')
subprocess.run(['tar','-xzf','../source.tar.gz'],check=True)
def run(*args): subprocess.run(args,check=True)
run('git','init','-q','--template=')
run('git','add','-f','.')
run('git','-c','user.name=fixture','-c','user.email=fixture@example.invalid','commit','-qm','Temporary 7d3b6ebb21d40bc9883bd0eab410047577f7cd05b95dadff65c9b33925df5b8b validation snapshot')
run('git','rev-parse','HEAD')
run('rustc','--version')
run('cargo','--version')
cmd='cargo test --locked --offline -j2 --no-fail-fast -p vepo-core -p vepo-direct -p vepo-cli --lib --test capture_off_isolation --test e2e'.split()
print(cmd,flush=True)
proc=subprocess.Popen(cmd,start_new_session=True)
(root/'cargo.pid').write_text(str(proc.pid))
deadline=time.monotonic()+1800
while proc.poll() is None:
    if time.monotonic()>deadline or int(subprocess.check_output(['du','-sk',str(root)]).split()[0])>6200000:
        os.killpg(proc.pid,signal.SIGTERM)
        proc.wait()
        break
    time.sleep(4)
if Path('target/debug/vepo').exists(): run('target/debug/vepo','--version')
print('exit',proc.returncode,flush=True)
(root/'done').write_text(str(proc.returncode))


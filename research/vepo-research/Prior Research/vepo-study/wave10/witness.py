import subprocess as sp,os,tempfile,shutil
from pathlib import Path
def witness(base):
    with tempfile.TemporaryDirectory()as tmp:
        root=Path(tmp)
        shutil.copytree(base/'scripts',root/'scripts')
        (root/'Cargo.toml').write_text('[workspace]\nmembers=["crates/demo"]\nresolver="2"\n')
        crate=root/'crates/demo';(crate/'src').mkdir(parents=True)
        (crate/'Cargo.toml').write_text('[package]\nname="demo"\nversion="0.1.0"\nedition="2021"\n')
        (crate/'src/lib.rs').touch()
        def run(*args,env=None):
            return sp.check_output(args,cwd=tmp,text=True,env=env)
        run('git','init','-q')
        run('git','add','.')
        tree=run('git','write-tree').strip()
        commit=run('git','-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit-tree',tree,'-m','fixture').strip()
        run('git','update-ref','HEAD',commit)
        (crate/'src/line\nbreak.rs').touch()
        env={k:v for k,v in os.environ.items()if not k.startswith(('CHECK_','VEPO_'))}
        print(run('git','ls-files','--others','--exclude-standard'))
        print(run('bash','scripts/check.sh',env=dict(env,CHECK_BASE=commit,CHECK_DRY_RUN='1',CARGO_NET_OFFLINE='true')))
if __name__=='__main__':
    import sys
    witness(Path(sys.argv[1]))

from mod294 import *
from hashlib import sha256
R,D,A=inputs(os.environ["CACHE294"])
exe=subprocess.check_output(['rustup','which','rustfmt'],text=True).strip()
assert sha256(Path(exe).read_bytes()).hexdigest()=='c62df63e460313be5b330d02ee95735fb170f5e57f7211606bc145ce3c09f9a5'
for k,X in enumerate(states(R,D,A)):
    if k not in (0,4,21):continue
    with TemporaryDirectory(dir=os.environ.get('TMPDIR'))as tmp:
        cfg=Path(tmp)/'rustfmt.toml'
        cfg.write_bytes(b'')
        n=0
        for p,b in X.items():
            if p.startswith('crates/vepo-project/src/')and b:
                assert '..'not in Path(p).parts
                n+=len(b)
                assert n<8000000
                q=Path(tmp)/p
                q.parent.mkdir(parents=True,exist_ok=True)
                q.write_bytes(b)
        run=subprocess.run([exe,'--edition','2021','--emit','stdout','--config-path',cfg,'--color','never','crates/vepo-project/src/lib.rs'],cwd=tmp,capture_output=True)
        print(k,n,run.returncode,len(run.stdout),run.stderr.decode().replace(tmp,'TMP').strip()[:300])

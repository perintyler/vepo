import subprocess as sp
from pathlib import Path
root = Path(__file__).resolve().parent
src = 'crates/vepo-direct/src/source.rs'
for ref, path, local in [
    ('d6036f206787580a4b0f6d8548b43e1579589ecf',src,'base.rs'),
    ('576b0422202e751e05e6706fedef85f3e2cd4a0bf59c0fbbbfffbd72b1d4dc4a',src,'head.rs'),
    ('b24870847a048fcb95fd0b3ae4581b6907d37e362991baccae028b8c090194f5','research/possibility/selected.txt','selected.txt')]:
    data=sp.check_output(['vepo','read',ref,path])
    assert data==(root/local).read_bytes()
    for pat in ['fn lookup<T>', 'fn lookup']:
        r=sp.run(['vepo','grep',ref,pat,path],capture_output=True)
        assert not r.stderr and r.returncode == int(pat.encode() not in data)
        assert bool(r.stdout.strip()) == (pat.encode() in data)
        print(ref,local,pat,repr(r.stdout.decode()))

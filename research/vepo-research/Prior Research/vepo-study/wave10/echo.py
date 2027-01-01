from pins import *
from held.check import Workspace,BASH
def check():
    results={}
    for k in ('a','b','final'):
        folder=base/'final'if k=='final'else base/'submissions'/k
        with tempfile.TemporaryDirectory()as t:
            work=Workspace(Path(t),folder)
            work.write('crates/core/src/first\nsecond.rs')
            r=sp.check_output([BASH,'-O','xpg_echo','scripts/check.sh'],env=work.env,cwd=work.root)
            line=next(line for line in r.splitlines()if b'/first'in line)
            assert b'check: clippy crates: core-unit\n'in r
            results[k]=dict(line=line.decode(),ok=b'second.rs'in line)
    return results
if __name__=='__main__':
    r=check();print(r);save('echo',r)

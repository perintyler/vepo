"""Run from Vepo Slot. Check every ASCII pair classified together by the saved Rust."""
from pathlib import Path
import subprocess,hashlib,json,runpy,tempfile
here=Path(__file__).resolve().parent
pin='edee96e03d486ead2efa1ab3e5c03499b45fd672ef3b76bc83deb1a2413bb948'
path='crates/vepo-project/src/syntax/go_classes.rs'
d=json.loads(subprocess.check_output(['vepo','read',pin,path,'--json']))
assert d['delta_id']==pin and d['path']==path and not d['executable']
s=d['content']
assert hashlib.sha256(s.encode()).hexdigest()=='b7c0f5302bee9fa986993a19bd9ad6ea86324326445782d99ce7890ca4e56a47'
fn=s[s.index('fn class('):s.index('fn key(')]
with tempfile.TemporaryDirectory() as t:
    out=Path(t)/'mapping'
    src=fn+'\nfn main(){for x in 0..=255u8{println!("{}",class(x));}}'
    subprocess.run(['rustc','--edition','2021','-o',out,'-'],text=True,input=src,check=True)
    mapping=list(map(int,subprocess.check_output([out]).split()))
tape=runpy.run_path(str(here/'classes.py'))['rows']
assert len(mapping)==256
pairs=0
for c,d in enumerate(mapping):
    assert mapping[d]==d
    if c!=d:
        assert c in range(33,127) and d in range(33,127)
        assert tape[c]==tape[d]
    for z in range(c):
        if d==mapping[z]:
            assert tape[c]==tape[z]
            pairs+=1
print('rust classes',len(set(mapping[:128])),'merged pairs',pairs)
print('compared bytes',[(chr(x),chr(y)) for x,y in enumerate(mapping) if x!=y])

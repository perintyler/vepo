import json
from hashlib import sha256
from pathlib import Path
here=Path(__file__).parent
def read(file,prefix,expected):
    p=here.parent/file
    assert sha256(p.read_bytes()).hexdigest()==expected
    return [json.loads(s[len(prefix):]) for s in p.read_text().splitlines() if s.startswith(prefix)]
trace=read('learn597/inspect.log','certificate ','1b2dd861938f28da9cda2647b885a44f714e74216127a98ab1ac56582d035ca2')
split=read('branch598/proof.log','proof ','03de5a3ad1969779665716c0749df249b4a5b3ace4aa971417834ea24d789b07')
assert len(trace)==200 and len(split)==245
cuts=sorted({(tuple(sorted(set(L)-{900000})),tuple(J)) for L,J in [(l,j) for c,j,l,s in trace]+[(l,j) for l,j,v in split]})
print('[\n'+',\n'.join(json.dumps(q,separators=(',',':')) for q in cuts)+'\n]')

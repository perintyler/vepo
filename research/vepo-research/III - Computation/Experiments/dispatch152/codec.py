from dispatch import *
from pathlib import Path
from collections import Counter
import sys
print(sys.version)
def encode(a,tag):
    h=a.h
    code=a.planes[0]|(a.planes[1]<<h)|((a.root!=None)<<(2*h))
    table=([a.root] if a.root else [a.gates[k] for k in sorted(a.gates,key=int)])
    if a.terminal is not None:table.append(a.terminal)
    return wire(dict(pin=a.pin,h=h,table=table,tag=tag))+code.to_bytes((2*h+8)//8,'big')
def decode(packet):
    line,bits=packet.split(b'\n',1)
    obj=json.loads(line)
    h=obj['h']
    assert len(bits)==(2*h+8)//8
    m=(1<<h)-1
    code=int.from_bytes(bits,'big')
    assert code>>(2*h+1)==0
    a,b,root=code&m,(code>>h)&m,code>>(2*h)
    labels=iter(obj['table'])
    gates={str(2*i+j):next(labels) for i in range(h) for j,x in enumerate((a,b)) if (x>>i)&1}
    index=Index(obj['pin'],[a,b],next(labels) if root else None,gates,next(labels) if not (root or a&b) else None,h)
    assert not list(labels)
    return index,obj['tag']
p=Path(__file__).resolve().parent
for f in (1,2):
    size=Counter()
    body=bytearray()
    for line in (p/f'receipts{f}.jsonl').read_bytes().splitlines():
        obj=json.loads(line)
        a=Index(**obj['index'])
        packet=encode(a,obj['tag'])
        assert decode(packet)==(a,obj['tag'])
        body.extend(len(packet).to_bytes(4,'big'))
        body.extend(packet)
        size.update(n=1,raw=len(packet),compressed=len(zlib.compress(packet,9)))
    (p/f'packed{f}.bin').write_bytes(body)
    print(f,size,'framed',len(body),'joint zlib',len(zlib.compress(bytes(body),9)))

from dispatch import *
from pathlib import Path
from collections import Counter
import sys,ast
print(sys.version)
dest=Path(__file__).resolve().parent
X=dest.parent/'diamonds150'
for f in (1,2):
    line=(X/f'test{f}.txt').read_text().splitlines()[1].split(' ',10)
    meta=line[5:10]+[ast.literal_eval(line[10])]
    cases=json.loads((X/f'payload{f}.json').read_bytes())['trace']
    stats=Counter()
    records=[]
    rows=[]
    packets=[]
    for t,c in enumerate(cases):
        tape=c['result']['implicit']['tape']
        idx=compile_index(meta,tape)
        tag=dict(epoch=t,tape=sha256(wire(tape)).hexdigest(),layout=sha256(wire(meta)).hexdigest())
        packet=wire(dict(tag=tag,index=idx.__dict__))
        packets.append(packet)
        rebuilt=Index(**json.loads(packet)['index'])
        seq=list(range(64))
        projected=[rebuilt.report(o) for o in [[j] for j in seq]+[seq,seq[::-1]]]
        assert projected==[q['report'] for q in c['observed']]
        table=[];codes=[]
        for x in seq:
            item=idx.lookup(x)
            if item not in table:table.append(item)
            codes.append(table.index(item))
        assert len(table)<=8
        packed=sum(code<<(3*j) for j,code in enumerate(codes)).to_bytes(24,'big')
        forms=dict(index=packet,full=wire(dict(tag=tag,reports=projected)),factor=wire(dict(tag=tag,pin=idx.pin,h=6,table=table))+packed,evidence=wire(tape))
        for k,v in forms.items():stats.update({k:len(v),k+'Z':len(zlib.compress(v,9))})
        records.append(rebuilt)
        rows.append(projected[:64])
    for i,a in enumerate(records):
        for j,b in enumerate(records):
            changed=[x for x in range(64) if rows[i][x]!=rows[j][x]]
            assert a.changed(b)==(len(changed),changed[0] if changed else None),(i,j,a,b)
            stats.update(pairs=1,compared=64,changed=len(changed))
    print(f,stats,'layout bytes',len(wire(meta)))
    (dest/f'receipts{f}.jsonl').write_bytes(b''.join(packets))


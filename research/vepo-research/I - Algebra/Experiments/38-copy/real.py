from collections import Counter
from pathlib import Path
import zlib

from git_line_order import load
from line_wire import GAP, RANK, encode, decode, apply
from measure_wire import align
from invariant_copy import number, Index, pack, unpack


def greedy(s,t):
    idx=Index(s+t)
    i=raw=0
    wire=bytearray()
    while i<len(t):
        v=0
        j=i
        while j<len(t):
            d=idx.arcs[v].get(t[j])
            if d is None or idx.end[d]>=len(s)+j+1:
                break
            v=d
            j+=1
        if j-i<4:
            i+=1
            continue
        if raw<i:
            wire+=b'\0'+number(i-raw)+t[raw:i]
        wire+=b'\1'+number(j-i)+number(idx.end[v])
        raw=i=j
    if raw<len(t):
        wire+=b'\0'+number(len(t)-raw)+t[raw:]
    return bytes(wire)


def test():
    ids,_,regular,opaque,source=load()
    print(ids[-1],source,zlib.ZLIB_RUNTIME_VERSION)
    cost=Counter()
    counts=Counter()
    operations=[Counter() for _ in range(3)]
    for path,versions in sorted(regular.items()):
        for (_,s),(_,new) in zip(versions,versions[1:]):
            if counts['cases']>=120 or len(s)+len(new)>90000 or counts['aligned']+len(s)+len(new)>3000000:
                continue
            counts['aligned']+=len(s)+len(new)
            edits=align(s,new)
            t=b''.join(data for _,_,data in edits)
            if len(s)+len(t)>90000 or counts['index']+len(s)+len(t)>1500000:
                continue
            raw=min((encode(s,edits,k) for k in (GAP,RANK)),key=len)
            assert decode(s,raw)==edits and apply(s,edits)==new
            meta=len(raw)-len(t)
            bases=(s,b'\n'+s)
            f=pack([s],t,operations[0])
            both=pack(bases,t,operations[1])
            empty=pack([b''],t,operations[2])
            quick=greedy(s,t)
            compressed=zlib.compress(t,9)
            assert len(f)<=len(quick) and len(f)<=len(both)
            assert zlib.decompress(compressed)==unpack(s,f,len(t))==unpack(s,quick,len(t))==t
            assert unpack(b'',empty,len(t))==t
            for base in bases:
                tail=base[len(base)-len(s):]
                assert unpack(base,both,len(t))==unpack(tail,f,len(t))==t
            try:
                ok=unpack(bases[1],f,len(t))==t
            except ValueError:
                ok=False
            sizes=dict(raw=len(t),zlib=len(compressed),fixed=len(f),greedy=len(quick),
                       invariant=len(both),tail=len(number(len(s)))+len(f),output=len(empty))
            for k,v in sizes.items():
                cost[k]+=meta+v
            counts.update(dict(cases=1,index=len(s)+len(t),hunks=len(edits),literals=len(t),
                               stale_failure=not ok,strict=len(f)<len(quick),lost=len(f)<len(both),
                               beats_zlib=len(f)<len(compressed),metadata=meta))
    print(dict(counts))
    print(dict(cost))
    print([dict(o) for o in operations])


if __name__=='__main__':
    test()

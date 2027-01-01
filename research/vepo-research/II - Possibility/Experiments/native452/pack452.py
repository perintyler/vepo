from priority451 import *
from selected452 import compile_length
from tails447 import pool
from pathlib import Path
from hashlib import sha256
from collections import defaultdict
def pack(data):
    A=defaultdict(list)
    g=Program()
    words=[]
    links=[]
    rng=Random(451)
    L=Work()
    for n in range(max(data)+1):
        A["roots"].append(len(A["rootpos"]))
        A["fixed"].append(data[n].fixed.bit_count() if n in data else 0)
        A["mass"].append(data[n].mass if n in data else 0)
        if n not in data:continue
        t=data[n]
        assert n*max(1,t.mass)<2**32
        flags={}
        for b in bits(t.optional):
            words.append(t.words[b.bit_length()-1])
            flags[b]=[]
            links.append(flags[b])
        P,S=discover(t,L,rng)
        for i,buckets in zip(P,compile_length(t,g,P),strict=True):
            A["rootpos"].append(i)
            A["first"].append(len(A["label"]))
            for byte,(mask,tab) in buckets.items():
                j=len(A["label"])
                A["label"].append(byte)
                A["start"].append(len(A["cost"]))
                for k,bit in enumerate(bits(mask)):
                    assert k<16 and j<65536
                    flags[bit].append(j<<16|1<<k)
                for x in sorted(tab):
                    value,q=tab[x]
                    A["cost"].append(value)
                    A["program"].append(q)
        assert all(len(v)==len(P) for v in flags.values())
    A["roots"].append(len(A["rootpos"]))
    A["first"].append(len(A["label"]))
    for s,items in zip(words,links,strict=True):
        A["updates"].append(len(A["change"]))
        A["change"].extend(items)
        A["lengths"].append(len(s))
    heads=[q for q in range(2,len(g.nodes)) if type(g.nodes[q][0])==int]
    tails=[q for q in range(2,len(g.nodes)) if type(g.nodes[q][0])==bytes]
    ren={q:i for i,q in enumerate([0,1]+heads+tails)}
    A["program"]=[ren[q] for q in A["program"]]
    for i,e in [(0,()),(0,())]+[g.nodes[q] for q in heads]:
        A["pos"].append(i)
        A["offset"].append(len(A["testbyte"]))
        for b,q in e:
            A["testbyte"].append(b)
            A["nextid"].append(ren[q])
    A["offset"].append(len(A["testbyte"]))
    for field,off,z in [("text","textoff",0),("sequence","probeoff",1)]:
        buf,ix=pool(g.nodes[q][z] for q in tails)
        A[field]=buf
        A[off]=[ix[g.nodes[q][z]] for q in tails]
    print("work",dict(g.L),dict(L),flush=True)
    print("heads",len(heads),"tails",len(tails),"links",len(A["change"]),"max",max(map(len,links)))
    return words,A
def code(A):
    src="#include <stddef.h>\n#include <stdint.h>\n#include <string.h>\n"
    total=0
    for name,row in A.items():
        assert min(row)>=0
        width=next(k for k in [8,16,32] if max(row)<1<<k)
        total+=width*len(row)//8
        src+="static const uint"+str(width)+"_t "+name+"[]={"+",\n".join(",".join(map(str,row[j:j+32])) for j in range(0,len(row),32))+"};\n"
    src+=Path(__file__).with_name("runner.c").read_text()
    print("bytes",total,"source",len(src),sha256(src.encode()).hexdigest(),flush=True)
    return src

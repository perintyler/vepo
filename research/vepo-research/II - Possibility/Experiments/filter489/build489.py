from rank474 import *
from spelling_program import Graph,flatten,emit
from pathlib import Path
import spelling_program
class Lazy(Dictionary):
    def compile_root(self,col):return []
    def direct(self,d):
        return [(self.n-1)*self.weight(d)+sum(self.negative_cost(d&p,self.sample&p&~d) for p in col.values()) for col in self.columns]

def compile_file(ts,models,menus,count,W,post):
    from choices489 import Decisions
    compressed=True
    a=defaultdict(list)
    for key in ('stride','base','remap'):a[key]=[0]
    g=Graph(W)
    policy=Decisions(a,ts,models,post,W)
    links=[[] for i in range(count)]
    for n in range(max(ts)+1):
        a['roots'].append(len(a['rootpos']))
        a['mass'].append(ts[n].mass if n in ts else 0)
        if n not in ts:continue
        t,M=ts[n],models[n]
        assert n*t.mass<1<<32
        for i in menus[n]:
            j=len(a['rootpos'])
            a['rootpos'].append(i)
            a['first'].append(len(a['label']))
            free=((1<<n)-1)^(1<<i)
            for (byte,parts,seq),(b,mask,_,tab) in zip(M.rank[i],M.details[i],strict=True):
                assert b==byte
                if not compressed:
                    parts=[(mask,1,None)]
                    seq=[tab[x] for x in sorted(tab)]
                assert seq[0]==tab[0] and len(seq)<=65536
                dest=len(a['label'])
                a['label'].append(byte)
                a['start'].append(len(a['cost']))
                for p,w,c in parts:
                    d=0
                    if c is not None:
                        d=len(a['stride'])
                        assert c[0]==0 and len(c)<=65536 and max(c)*w<65536
                        a['stride'].append(w)
                        a['base'].append(len(a['remap']))
                        a['remap'].extend(c)
                    else:assert w==1 and p.bit_count()<=16
                    for z,bit in enumerate(bits(p)):
                        links[bit.bit_length()-1].append((dest,j,n,d,1<<z))
                policy.bucket(a,n,t.columns[i][byte])
                sample=t.columns[i][byte]&t.sample
                W.charge("entries",len(seq),2000000)
                for keys0 in seq:
                    neg=sample&~keys0
                    q=g.build(t,keys0,neg,free)
                    value=g.verify(t,q,keys0,sample,free)
                    assert value==(n-1)*t.weight(keys0)+t.negative_cost(keys0,neg)
                    assert bool(q)==bool(keys0)
                    a["cost"].append(value)
                    u=policy.build(t,keys0,neg,free)
                    policy.verify(t,keys0,neg,free,u)
                    a["program"].append(u)
    assert len(a["rootpos"])<65536
    a["first"].append(len(a["label"]))
    a["roots"].append(len(a["rootpos"]))
    for row in links:
        a['updates'].append(len(a['dest']))
        assert len(row)==len(set(r[0] for r in row))
        for r in row:
            for key,v in zip(['dest','owner','lengths','digit','flipbit'],r,strict=True):a[key].append(v)
    a['updates'].append(len(a['dest']))
    policy.finish(a)
    src,size=emit(a)
    base=Path(spelling_program.__file__).with_name("spelling_runtime.h").read_text()
    assert src.endswith(base)
    return src.removesuffix(base)+policy.source(),size,a

def lazydata(cache,L):
    import menu473
    original=menu473.Dictionary
    try:
        menu473.Dictionary=Lazy
        return data(cache,L)
    finally:menu473.Dictionary=original

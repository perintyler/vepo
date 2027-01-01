"""Positive-gap and connectivity checks, including an isolated Vepo fixture."""
from collections import Counter
from itertools import combinations,product
from pathlib import Path
import tempfile
import os
import json
import subprocess
from fixture import fixture


def cost(bs,f):
    return sum(len({f[i] for i in batch}) for batch in bs)


def delta(bs,f,g):
    bs=tuple(bs)
    return cost(bs,tuple(zip(f,g,strict=True)))-cost(bs,f)


def partitions(n):
    if not n:
        yield ()
        return
    for p in partitions(n-1):
        for c in range(max(p,default=-1)+2):
            yield (*p,c)


def component(f,edges):
    labels=list(range(len(f)))
    for i,j in edges:
        if f[i]==f[j]:
            a,b=labels[i],labels[j]
            labels=[a if t==b else t for t in labels]
    return all((f[i]==f[j])==(labels[i]==labels[j]) for i,j in combinations(range(len(f)),2))


def checks():
    counts=Counter()
    for n in range(2,5):
        keys=list(partitions(n))
        pairs=list(combinations(range(n),2))
        for f in keys:
            for g in keys:
                split=[(x,y) for x,y in pairs if f[x]==f[y] and g[x]!=g[y]]
                for b in range(2,5):
                    gap=delta(product(range(n),repeat=b),f,g)
                    bound=n**b-2*(n-1)**b+(n-2)**b
                    assert (gap==0)==(not split)
                    assert (gap==bound)==(len(split)==1)
                    assert (gap>bound)==(len(split)>1)
                    counts['iid']+=1
        for bits in product(range(2),repeat=len(pairs)):
            edges=[p for p,b in zip(pairs,bits,strict=True) if b]
            universal=True
            for f in keys:
                complete=component(f,edges)
                universal &= complete
                ok=True
                for g in product(range(2),repeat=n):
                    if delta(edges,f,g)==0 and delta([tuple(range(n))],f,g)>0:
                        ok=False
                    counts['graph']+=1
                assert ok==complete
            assert universal==all(bits)
    f,g=(0,0,1,1),(0,1,0,1)
    for b in range(1,5):
        bs=list(product(range(4),repeat=b))
        assert cost(bs,f)==cost(bs,g)
        assert (delta(bs,f,g)>0)==(b>=2)
    print(counts)


def native(root):
    fixture(root)
    env={k:v for k,v in os.environ.items() if not k.startswith(('GIT_','VEPO_'))}
    env.update(GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL=os.devnull)

    def v(*args):
        p=subprocess.run(['vepo',*args],cwd=root,capture_output=True,text=True,
                         env=env,timeout=30,check=True)
        return p.stdout

    def read(ref):
        return json.loads(v('read',ref,'marker','--json'))
    refs=('base','aa','bb','cc')
    ids=[read(ref)['delta_id'] for ref in refs]
    assert len(set(ids))==4
    f=tuple(read(i)['content'].strip() for i in ids)
    g=[]
    for j,i in enumerate(ids):
        v('compose',i,ids[3],'--as','probe'+str(j),'--fail-on-conflict')
        digest=read('probe'+str(j))['delta_id']
        g.append(read(digest)['content'].strip())
    assert f==('0','1','1','0') and g==['0','0','1','0']
    for b in range(1,6):
        gap=delta(product(range(4),repeat=b),f,g)
        assert gap==4**b-2*3**b+2**b
        print(f,g,b,gap)


if __name__=='__main__':
    if not __debug__:
        raise SystemExit("enable assertions")
    checks()
    with tempfile.TemporaryDirectory(prefix="refinement-") as folder:
        native(Path(folder))


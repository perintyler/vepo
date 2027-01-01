from collections import Counter
from pathlib import Path
import json,math
def bits(m):
    while m:
        yield m&-m
        m&=m-1
def graph(ds,a,b,w):
    full=(1<<len(a))-1
    index=[{x:0 for x in bits(d)} for d in ds]
    rows=[]
    for j,box in enumerate(a):
        inter=full
        for d,s,t in zip(ds,box,index):
            if d!=s:
                z=0
                for x in bits(s):z|=t[x]
                inter&=z
            for x in bits(s):
                t[x]|=1<<j
                w['index']+=1
        assert not inter&((1<<j)-1)
    for box in b:
        inter=full
        for d,s,t in zip(ds,box,index):
            if d!=s:
                z=0
                for x in bits(s):
                    w['word']+=1
                    z|=t[x]
                inter&=z
        rows.append(inter)
    return rows
def match(g,w,augment):
    who={}
    used=0
    for i in sorted(range(len(g)),key=lambda i:(g[i].bit_count(),i)):
        layer=[i]
        prev={i:None}
        visited=0
        found=False
        for j in layer:
            p=g[j]&~used
            if p:
                x=p&-p
                used|=x
                while True:
                    who[x]=j
                    w['matches']+=1
                    if prev[j] is None:break
                    x,j=prev[j]
                found=True
                break
            if not augment:break
            for x in bits(g[j]&~visited):
                visited|=x
                w['arc']+=1
                assert w['arc']<=5000000
                u=who[x]
                if u not in prev:
                    prev[u]=x,j
                    layer.append(u)
        if not found:w['failed']+=1
    return {x.bit_length()-1:j for x,j in who.items()}
if __name__=='__main__':
    names,ds,boxes=json.loads(Path('events.json').read_text())
    a=[b for b in boxes if sum(d!=s for d,s in zip(ds,b))==6]
    b=[z for z in boxes if sum(d!=s for d,s in zip(ds,z))!=6]
    w=Counter()
    g=graph(ds,a,b,w)
    print(len(a),len(b),sum(x.bit_count() for x in g),Counter(x.bit_count() for x in g),w)
    for augment in (False,True):
        w=Counter()
        found=match(g,w,augment)
        print('matching',augment,len(found),w)
    if len(found)==len(b):
        out=[]
        for j,z in enumerate(a):
            allowed=b[found[j]] if j in found else ds
            out.append([(x&y&-(x&y)).bit_length()-1 for x,y in zip(z,allowed)])
        Path('suite.json').write_text(json.dumps(out))

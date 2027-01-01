from scan149 import *
from collections import Counter,defaultdict
from atomic_groups import Groups
from itertools import accumulate
from operator import or_
from source import index_file
from products import bits
def load(folder,fn):return json.loads((E.parent/folder/(fn+'.json')).read_bytes())
def line(buf,i):
    k=buf.find(b'\n',i)
    return buf[buf.rfind(b'\n',0,i)+1:k+1 if k!=-1 else len(buf)]
def endpoint(files,records,mode):
    if mode=='lex':return index_file(files)
    P=defaultdict(list)
    D=set()
    for p,buf in files.items():
        if not buf:continue
        err,F,C=records[sha256(buf).hexdigest()]
        for i,end,body,n,recv,a,b,impl in F:
            assert 0<=i<=a<b<=body<=end<=len(buf)
            if mode=='line':key=line(buf,a)
            if mode=='exact':key=buf[i:body]
            if mode=='arity':key=(n,recv)
            if mode=='path':key=None
            P[buf[a:b]].append((p,key))
        for owner,i,end,n,a,b,kind in C:
            assert 0<=owner<=i<=a<b<=end<=len(buf)
            if mode=='line':key=line(buf,a)
            if mode=='exact':key=buf[i:end]
            if mode=='arity':key=(n,kind)
            if mode=='path':key=None
            D.add((buf[a:b],p,key))
    return P,D
def graph(side,index):
    names={n for row in side for n in row[0] if max(len(p.get(n,[])) for p,d in side)==1}
    edges=defaultdict(Counter)
    keep={}
    providers={n:[p[n][0] if n in p else None for p,d in side] for n in names}
    def imply(one,two,cause):
        if one!=two:edges[index[one],index[two]][cause]+=1
    for n,(a,b) in providers.items():
        if a and b:imply(b[0],a[0],'duplicate')
    exempt=0
    for key in side[0][1]|side[1][1]:
        n,p,_=key
        if n not in names:continue
        a,b=providers[n]
        present=[i for i in (0,1) if key in side[i][1]]
        seen={providers[n][i] for i in present}
        if None in seen:
            exempt+=1
            continue
        keep[key]=seen
        if a==b:continue
        if len(present)==2:imply(a[0],b[0],'both')
        elif present[0]==0:imply(a[0],p,'old')
        else:imply(p,b[0],'new')
    return providers,keep,edges,exempt
def reach(n,edges):
    closure={1<<i:1<<i for i in range(n)}
    for j,k in edges:closure[j]|=k
    for x in closure:
        for y in closure:
            if x&closure[y]:closure[y]|=closure[x]
    return {(j,k) for j,row in closure.items() for k in bits(row^j)}
def check(side,index,providers,keep,path,edges,stats):
    for x in path:
        got={}
        dup=False
        for i in (0,1):
            for name,row in side[i][0].items():
                if name in providers and bool(x&index.get(row[0][0],0))==i:
                    if name in got:dup=True
                    got[name]=row[0]
        active=(d for i in (0,1) for d in side[i][1] if d in keep and bool(x&index.get(d[1],0))==i)
        agree=not dup and all(got.get(d[0]) in keep[d] for d in active)
        assert agree==all(not j&x or x&k for j,k in edges)
        stats['visits']+=sum(len(p)+len(d) for p,d in side)
def run(folders):
    records=json.loads((E/'records.json').read_bytes())
    print('blobs',len(records),sum(v[0] for v in records.values()),sum(n<0 for e,f,c in records.values() for *_,n,recv,a,b,impl in f),sum(n<0 for e,f,c in records.values() for owner,i,end,n,a,b,kind in c),sum(body==end for e,f,c in records.values() for i,end,body,*_ in f))
    controls=load('integrity144','integrity')
    atomic=load('atomic148','cached')
    out={}
    for tag,r,a,b in cases143(folders):
        entry=out[tag]={}
        src=controls[tag]
        index={p:1<<i for i,p in enumerate(src['paths'])}
        n=len(index)
        seq=list(accumulate((sum(index[p] for p in y) for y in atomic[tag]['batches']),or_,initial=0))
        raw=list(accumulate((index[p] for p in r['plan']['order']),or_,initial=0))
        seen={}
        for mode in ['lex','line','exact','arity','path']:
            side=[endpoint(x,records,mode) for x in [a,b]]
            providers,keep,edges,exempt=graph(side,index)
            clauses=sorted((-j.bit_length(),k.bit_length()) for j,k in edges)
            groups=Groups(src['paths'],clauses)
            seen[mode]=reach(n,edges)
            if mode=='lex':assert groups.units==src['groups'] and seen[mode]==reach(n,[(1<<(-u-1),1<<(v-1)) for u,v in src['rules']])
            if mode=='path':
                for key in ['line','exact','arity']:assert seen[mode]<=seen[key]
            stats=Counter()
            assert seq[-1]==raw[-1]==(1<<n)-1
            check(side,index,providers,keep,seq+raw,edges,stats)
            assert stats['visits']<=40000000
            violations=lambda path:sum(any(x&j and not x&k for j,k in edges) for x in path)
            row=dict(N=len(providers),D=len(keep),exempt=exempt,edges=[[j,k,dict(v)] for (j,k),v in sorted(edges.items())],units=groups.units,atomic=violations(seq),raw=violations(raw),reach=len(seen[mode]),visits=stats['visits'])
            entry[mode]=row
            print(tag,mode,len(edges),len(groups.units),max(g.bit_count() for g in groups.units),len(seen[mode]),len(seen[mode]-seen['lex']),len(seen['lex']-seen[mode]),row['atomic'],row['raw'],flush=True)
    print('total',sum(s['visits'] for r in out.values() for s in r.values()))
    (E/'output.json').write_text(json.dumps(out,sort_keys=True))
if __name__=='__main__':run(sys.argv[1:])

from methods269 import *

def admit(S,x,w):
    w.charge("subset",1+len(S))
    if any(not a&~x for a in S):return
    w.charge("admit",1,200000)
    S.difference_update([a for a in S if not x&~a])
    S.add(x)

def hit(edges,w):
    row={0}
    for e in sorted(set(edges),key=lambda x:(x.bit_count(),x)):
        nxt=set()
        for x in sorted(row):
            if x&e:admit(nxt,x,w)
            else:
                for b in bits(e):admit(nxt,x|b,w)
        row=nxt
    return row

def splits(X,Y,bad,w):
    parts=[]
    U=X
    while U:
        a=U&-U
        while True:
            w.charge("growth",2*X.bit_count()*Y.bit_count())
            b=sum(1<<y for y in indices(Y)if any((x,y)not in bad for x in indices(a)))
            h=sum(1<<x for x in indices(X)if any((x,y)not in bad for y in indices(b)))
            if h==a:break
            assert h&a==a
            a=h
        parts.append((a,b))
        U^=a
    assert union(b for a,b in parts)==Y
    n=1<<(len(parts)-1)
    assert n-1<=4096
    out=set()
    for k in range(1,n):
        I=union(parts[t][0]for t in indices(k))
        J=union(parts[t][1]for t in indices(k))
        w.charge("cross",X.bit_count()*Y.bit_count())
        E=[bad[x,y]for x,y in product(indices(X),indices(Y))if ((I>>x)^(J>>y))&1 and bad[x,y]]
        for p in hit(E,w):admit(out,p,w)
    return out

def observe(args):
    root=Path(__file__).parent.parent
    hist=(root/'midpoint174'/'history.txt').read_text().splitlines()
    data={};groups=[]
    for a,folder in zip(['transfer139','midpoint174','history118'],args,strict=True):
        ix=json.loads((root/a/'sources.json').read_bytes())
        groups.append(set(ix))
        for ref in ix:data[ref]=fetch(ix,folder,ref)
    tables=reader(list(dict.fromkeys(v for r in sorted(data)for v in data[r].values()if v)))
    for label,G in zip('ABCD',[*groups[:2],groups[0]|groups[1],groups[2]]):
        refs=sorted(G,key=hist.index,reverse=True)
        w=Work()
        donors=[data[r]for r in refs]
        raw=scan_once(donors,w)
        paths=sorted(set().union(*donors))
        level=audit(raw,paths,tables,w)
        D,d,u=raw
        print('cohort',label,w)
        yield label,(D,d,{k:m for k,m in u.items()if level.get(k,-1)>=3}),paths,w

def explain(raw,w):
    D,d,u=raw
    F=(1<<len(D[0]))-1
    S,A,defs,t=derive(raw,F,F,w)
    _,B,_,_=derive((D,d,{}),F,F,w)
    keys=sorted(t)
    cells=defaultdict(dict)
    for h,k in enumerate(keys):
        name,i,line=k
        row={i:t[k]}
        for (j,r),m in defs[name].items():
            if m&t[k]:row[j]=row.get(j,F)&~m
        if not all(row.values()):continue
        (i,a),(j,b)=sorted((j,m)for j,m in row.items()if m!=F)
        for cell in product(indices(a&S[i]),indices(b&S[j])):
            w.charge('cell',1)
            z=cells[i,j]
            z[cell]=z.get(cell,0)|(1<<h)
    for i,row in enumerate(A):
        for j,T in row.items():
            if i>=j:continue
            z=cells[i,j]
            for a,b in product(indices(S[i]),indices(S[j])):
                if j in B[i]and not B[i][j][a]>>b&1:z[a,b]=0
                assert ((a,b)in z)==(not T[a]>>b&1)
    return S,A,cells,keys,defs

if __name__=='__main__':
    for label,raw,paths,w in observe(sys.argv[1:]):
        S,A,cells,keys,defs=explain(raw,w)
        names=sorted(set(k[0]for k in keys))
        for group in [True,False]:
            out=set()
            for (i,j),z in sorted(cells.items()):
                bad={cell:union(1<<names.index(keys[h][0])for h in indices(m)) for cell,m in z.items()}if group else z
                O=splits(S[i],S[j],bad,w)
                if O:print("pair",i,j,paths[i],paths[j],len(O),Counter(m.bit_count()for m in O))
                for x in sorted(O):admit(out,x,w)
            print("minimal",group,len(names if group else keys),len(out),Counter(x.bit_count()for x in out))
            if group:
                for x in sorted(out)[:20]:print("names",[names[j].decode()for j in indices(x)])
            else:
                for h in indices(union(out)):
                    name,i,line=keys[h]
                    print('key',h,i,name,line.strip()[:160],[(j,r.strip()[:130])for j,r in defs[name]][:4])
        print('work',w,flush=True)

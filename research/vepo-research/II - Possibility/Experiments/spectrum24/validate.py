from prepare import *
from collections import Counter
from closure import ranked,Work
from subprocess import run
import io,re

def parse(blob):
    pairs={}
    mass={}
    for row in blob.splitlines():
        op,*rest=row.split()
        i,j,*counts=map(int,rest)
        if op=='M':
            mass[i]=[j]+counts
        else:
            assert op=='P'
            pairs[i,j]=(counts[:-1],counts[-1])
    return pairs,mass

def small(exe):
    rng=random.Random(221)
    steps=cases=visits=checks=0
    for n in range(2,8):
        bits=list(range(1,n+1))
        for _ in range(8):
            f=[(-i,j) for i in bits for j in bits if i!=j and rng.randrange(5)==0]
            buffer=io.StringIO()
            graph=write(buffer,n,f,bits)
            res=run([exe],text=True,capture_output=True,input=buffer.getvalue(),check=True)
            calls,joins=map(int,re.findall('(?:calls|joins) ([0-9]+)',res.stderr))
            assert calls+joins<=2000000
            visits+=calls+joins
            pairs,mass=parse(res.stdout)
            assert len(pairs)==n*(n-1)
            feasible=[x for x in range(1<<n) if all(not x>>(-a-1)&1 or x>>(b-1)&1 for a,b in f)]
            values={ij:Counter() for ij in pairs}
            for p in range(1<<n):
                dist=sorted(((p^x).bit_count(),x) for x in feasible)
                steps+=len(dist)
                for (i,j),(counts,w) in pairs.items():
                    loss=next(d for d,x in dist if not x>>i&1 or x>>j&1)-dist[0][0]
                    values[i,j][loss]+=1
                    if w==p: assert loss==sum(c>0 for c in counts)
            for ij,(counts,w) in pairs.items():
                assert values[ij]==Counter(hist(counts,1<<n))
                checks+=1
            cases+=1
    assert steps<=1000000
    print('tiny',cases,steps,checks,visits)
def hist(tails,total):
    return {i:a-b for i,(a,b) in enumerate(zip([total]+tails,tails+[0])) if a!=b}

def real(blob):
    pairs,mass=parse(blob)
    n,r,order,free,f=realset()
    p=Preferences(n,r,order+free[2:])
    def mask(row):
        return sum(1<<(p.order[k]-1) for k in range(n) if row>>k&1)
    index={x:k for k,x in enumerate(order)}
    winner={(int(i),int(j)):int(c) for i,j,c,*_ in list(csv.reader((base/'ancestor20'/'pairs.csv').open()))[1:]}
    expect={}
    for row in (base/'regret22'/'real.txt').read_text().splitlines():
        if row.startswith('-'):
            a,b=map(int,row.split()[:2])
            expect[-a,b]=ast.literal_eval(row[row.index('{'):row.index('}')+1])
    scale=n-len(order)
    total=1<<n
    print('cases',len(pairs),'scale',scale)
    maxes=Counter()
    strict=equal=0
    tight=0
    combined={}
    rows=[]
    for (i,j),wc in sorted(winner.items()):
        sub=[v for v in (i,j) if v in free]
        rename=dict(zip(free[:len(sub)],sub))
        rev={v:k for k,v in rename.items()}
        a,b=index[rev.get(i,i)],index[rev.get(j,j)]
        t,w=pairs[a,b]
        counts=[v<<scale for v in t]
        for q,num in enumerate(counts,1):
            product=(mass[2*a][q]<<scale)*(mass[2*b+1][q]<<scale)
            assert num*total<=product
            strict+=num*total<product
            equal+=num*total==product
        dist=hist(counts,total)
        assert sum(dist.values())==total and min(dist.values())>0
        if (i,j) in expect: assert dist==expect[i,j]
        assert 0<=counts[0]<=wc and bool(counts[0])==bool(wc)
        e=sum(counts)
        m=max(dist)
        maxes[m]+=1
        tight+=m==len(counts)
        positive=sum(1<<(rename.get(v,v)-1) for k,v in enumerate(order) if w>>k&1)
        base_score=p.score(positive)
        down=mask(p._down[p._level[i]])
        up=mask(p._up[p._level[j]])
        assert base_score-max(p.score(positive&~down),p.score(positive|up)-2*(up&~positive).bit_count())==m
        if m:
            opt=p.least(positive)
            assert min((opt&down).bit_count(),(up&~opt).bit_count())==m
        combined[i,j]=(m,counts[0],e,wc-counts[0],positive)
        rows.append([i,j,m,wc-counts[0],positive]+[dist.get(x,0) for x in range(m+1)])
    print('prior',len(expect),'maxes',sorted(maxes.items()),'tight',tight,'strict tails',strict,'equal',equal)
    for k in range(4):
        print('best',k,sorted(((v[k],key) for key,v in combined.items()),reverse=True)[:5])
    rng=random.Random(643)
    chosen=set(sorted(combined,key=lambda ij:combined[ij],reverse=True)[:20])|set(expect)
    while len(chosen)<80: chosen.add(rng.choice(sorted(combined)))
    ops=0
    for i,j in sorted(chosen):
        m,_,_,_,positive=combined[i,j]
        g=[1 if positive>>k&1 else -1 for k in range(n)]
        wk=Work()
        before=ranked(g,r,work=wk)[0][0]
        after=ranked(g,r+((-i,j),),work=wk)[0][0]
        assert before-after==m
        ops+=wk.arc_visits
    print('flows',len(chosen)*2,ops)
    with open(sys.argv[3],'w') as file:
        out=csv.writer(file,lineterminator='\n')
        out.writerow(['i','j','max','ties_only','positive_witness']+['loss_'+str(q) for q in range(max(maxes)+1)])
        for row in rows: out.writerow(row+[0]*(max(maxes)+6-len(row)))

if __name__=='__main__':
    if sys.argv[1]=='small': small(sys.argv[2])
    else: real(Path(sys.argv[2]).read_text())

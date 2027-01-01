from force554 import *
from visit_route import targets

def read():
    p=Path(__file__).parent.parent/'both553'/'pure.log'
    assert sha256(p.read_bytes()).hexdigest()=='f61d60889526481ce1b6ca2f3c1f7fd946424aaa8120347af70adc1115231da2'
    L,Q=next(json.loads(s[5:]) for s in p.read_text().splitlines() if s.startswith('json '))
    return [(Fraction(t),a,b,z) for t,a,b,z in L]

def main():
    a,F,C,D,X=begin()
    d=D[0]
    donor=build(a,d)
    streams=dict(zip(a.atlas.paths,a.atlas.streams))
    L=read()
    B=defaultdict(list)
    target=[presence(d,r,g) for p,t,r,g,b,v in F]
    idx=defaultdict(list)
    units=[]
    for c in C:
        if len(c)==1:units.append(c[0])
        else:
            for i in c:idx[-i].append(c)
    for i,(p,t,r,g,b,v) in enumerate(F):B[p].append(i)
    def live(z,i):return target[i]^bool(z>>i&1)
    def active(z,p):return [j for j in B[p] if live(z,j)]
    def data(j):
        p,t,r,g,b,v=F[j]
        return streams[p][t][1]
    w=Work()
    stats=Counter()
    for h in range(1,len(L)):
        t,u,b,z=L[h]
        y=L[h-1][3]
        gain=list(bits(z&~y))
        if not gain:continue
        i,=gain
        p,_,r,g,n,v=F[i]
        pre=active(y,p)
        post=active(z,p)
        change=list(bits(z^y))
        other=[j for j in change if F[j][0]!=p]
        parents=[(j,q) for j,(q,*_) in enumerate(F) if live(y,j) and live(z,j) and any(p in c for c in targets(q,data(j)))]
        absent=p not in donor
        singleton=len(pre)==len(post)==1 and post==[i]
        print('event',h,p,absent,[F[j][4] for j in pre],[F[j][4] for j in post],len(other),len(parents),data(i)[:43])
        stats['reversal']+=1
        stats['absent']+=absent
        stats['singleton']+=singleton
        stats['parent']+=bool(parents)
        stats['isolated']+=not other
        if absent and singleton:
            def value(j):
                return F[j][4]*(a.total-2*F[j][-1]+t*a.total)
            costs=[value(j) for j in B[p]]
            same=value(pre[0])==value(i)
            stats['tie']+=same
            stats['cheapest']+=same and value(i)==min(costs)
            stats['positive']+=min(costs)>0
            stats['lighter']+=F[i][4]<F[pre[0]][4]
            if same and value(i)!=min(costs):print('cheaper',[(j,data(j)[:28]) for j in B[p] if value(j)<value(i)][:3])
        if h in (23,188):
            for k in [y,z]:
                x=validate(C,F,target,k,w,idx,units)
                assert isinstance(x,dict)
                image=build(a,x)
                assert image[p]==b''.join(data(j) for j in active(k,p))
                print('sample',h,fingerprint(image),len(image[p]))
    print('summary',dict(stats),dict(w))
if __name__=='__main__':main()

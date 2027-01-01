from lanes506 import *
def matrix():
    pairs,stable,v=recover()
    w,u=Work(),Work()
    P=Pack(len(pairs),42)
    out={}
    for t,m in models(pairs,stable,v,w):
        z,_=vector(t,m,graph(t,m,w),v,P,12,u)
        delta=[2*z[0]-a-b for a,b in zip(z[1::2],z[2::2])]
        if max(delta)>0:out[t.n]=delta
    assert sum(max(r) for r in out.values())==3433*512
    totals=list(map(sum,zip(*out.values())))
    assert max(totals)==6657*128
    print('build',dict(w),dict(u))
    return out

def add(a,b):
    return a[0]+b[0],a[1]|b[1]

def solve(rows,w):
    # Thresholds reduce arbitrary maxima to weighted coverage.
    weights=[]
    cols=defaultdict(int)
    for r in rows:
        prev=0
        for z in sorted(set(r)-{0}):
            w.charge('threshold',len(r))
            for i,x in enumerate(r):
                if x>=z:cols[1<<i]|=1<<len(weights)
            weights.append(z-prev)
            prev=z
    def value(x):
        w.charge('sum',x.bit_count())
        return sum(weights[b.bit_length()-1] for b in bits(x))
    def reducecols(Q):
        keep=[]
        for i,x in sorted(Q,key=lambda p:(-p[1].bit_count(),p[0])):
            w.charge('dominance',len(keep))
            if x and not any(x&~y==0 for j,y in keep):keep.append((i,x))
        return tuple(keep)
    @cache
    def opt(Q):
        w.charge('states',1,400000)
        w.charge('entries',len(Q),2000000)
        if not Q:return [(0,0)]
        work=dict(Q)
        parts=[]
        while work:
            i,x=work.popitem()
            group=[(i,x)]
            for j,y in group:
                w.charge('split',len(work))
                addable=[k for k,z in work.items() if z&y]
                for k in addable:group.append((k,work.pop(k)))
            parts.append(tuple(reversed(group)))
        if len(parts)>1:
            acc=[(0,0)]
            for group in parts:
                part=opt(tuple(sorted(group,key=lambda p:(-p[1].bit_count(),p[0]))))
                w.charge('convolve',len(acc)*len(part))
                out=[(0,0)]*(len(acc)+len(part)-1)
                for i,a in enumerate(acc):
                    for j,b in enumerate(part):
                        out[i+j]=max(out[i+j],add(a,b))
                acc=out
            return acc
        i,x=Q[0]
        no=opt(Q[1:])
        yes=opt(reducecols((j,y&~x) for j,y in Q[1:]))
        out=[(0,0)]
        for k in range(1,max(len(no),len(yes)+1)):
            row=max(no[min(k,len(no)-1)],add((value(x),i),yes[min(k-1,len(yes)-1)]))
            if row[0]==out[-1][0]:break
            out.append(row)
        return out
    raw=tuple(cols.items())
    reduced=reducecols(raw)
    curve=opt(reduced)
    opt.cache_clear()
    greedy=[(0,0)]
    seen=0
    while seen!=(1<<len(weights))-1:
        gain,i=max((value(x&~seen),-i) for i,x in raw)
        seen|=cols[-i]
        greedy.append(add(greedy[-1],(gain,-i)))
    assert greedy[-1][0]==curve[-1][0]==sum(weights)
    return curve,greedy,(len(raw),len(reduced),len(weights))

def score(rows,s):
    return sum(max((r[b.bit_length()-1] for b in bits(s)),default=0) for r in rows)

def main():
    data=matrix()
    for n,r in data.items():print('row',n,[(i,x) for i,x in enumerate(r) if x])
    w=Work()
    rows=list(data.values())
    curve,greedy,size=solve(rows,w)
    print('sizes',size,len(curve),len(greedy),dict(w))
    for k in range(max(len(curve),len(greedy))):
        a,s=curve[min(k,len(curve)-1)]
        b,t=greedy[min(k,len(greedy)-1)]
        assert s.bit_count()<=k and score(rows,s)==a>=b==score(rows,t)
        print('opt',k,Fraction(a,16384),Fraction(b,16384),[i.bit_length()-1 for i in bits(s)])
if __name__=='__main__':main()

from series import *

def graph(groups):
    T=[[]]
    start=0
    final={}
    for g,idlist in enumerate(groups):
        ends=[]
        for w in idlist:
            if not w:
                assert g==len(groups)-1
                final[start]=1
                continue
            state=start
            for x in w[:-1]:
                T[state].append((x,len(T),1))
                state=len(T)
                T.append([])
            ends.append((state,w[-1]))
        for i,x in ends:
            T[i].append((x,len(T),1))
        start=len(T)
        T.append([])
    final[start]=1
    assert len(T)<=1000
    return T,{0:1},final

def profile(groups):
    B={0:1}
    for group in groups:
        C=Counter()
        for w in group:
            for n,x in B.items():
                C[n+len(w)]+=x
        B=C
    return B

def trial(groups,c):
    n=len(groups)//2
    B=profile(groups[n:])
    s=graph(groups)
    assert solve(s,B,1,c)=='yes'
    mass=prod(map(len,groups))
    c.update(cases=1,total=mass,states=len(s[0]))
    c['peak']=max(c['peak'],mass)
    assert sum(c[k] for k in ('edges','features','boundary','axpy','observations'))<10000000
if __name__=='__main__':
    for options in [('0','1'),('0','10')]:
        c=Counter()
        trial([options]*96,c)
        print(options,c)

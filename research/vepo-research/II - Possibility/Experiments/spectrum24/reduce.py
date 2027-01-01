from quota import *

def jobs():
    n,r,order,free,f=realset()
    group={}
    for i,v in enumerate(order):
        k=v-1
        if (up[k]&down[k]).bit_count()>1:
            key=('scc',up[k])
        else:
            key=('twins',up[k]^(1<<k),down[k]^(1<<k))
        group.setdefault(key,[]).append(i)
    classes={i:grp for grp in group.values() for i in grp}
    q={}
    for i,x in enumerate(order):
        for j,y in enumerate(order):
            if i!=j and not up[x-1]>>(y-1)&1:
                a,b=classes[i],classes[j]
                q[i,j]=a[0],b[int(a==b)]
    return q

if __name__=='__main__':
    q=jobs()
    if len(sys.argv)==2:
        for x,y in sorted(set(q.values())): print(x,y)
    else:
        def hist(file):
            return {(int(s[1]),int(s[2])):list(map(int,s[3:-1])) for line in Path(file).read_text().splitlines()
                    if (s:=line.split())[0]=='P'}
        full=hist('kernel.out')
        smaller=hist(sys.argv[2])
        for pair,counts in full.items():
            if pair not in q: assert not any(counts)
            else: assert smaller[q[pair]]==counts
        print(len(q),'nonredundant',len(smaller),'representatives')

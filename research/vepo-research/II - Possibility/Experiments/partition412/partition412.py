from symbols411 import *

def split(a,b,c):
    for k in sorted(a.keys()|b.keys()):
        for i in range(k):
            z=defaultdict(list)
            for x in sorted(a[k]|b[k]):
                z[x[i]].append(x)
            q=defaultdict(Counter)
            for s,w in c[k].items():
                q[s[i]][s]=w
            for byte,words in sorted(z.items()):
                fixed=tuple(s for s in words if s in a[k] and s in b[k])
                opts=tuple(s for s in words if s not in fixed)
                if q[byte]:
                    yield (k,i,byte),fixed,opts,q[byte]

def census(a,b,c):
    count=Counter()
    large=[]
    for key,f,o,q in split(a,b,c):
        n=len(o)
        count[n]+=1
        if n>=10:
            large.append((key,n,len(f),len(q)))
    print("conditional",sorted(count.items()),"total",sum(v<<k for k,v in count.items()))
    print("large",len(large),sorted(large,key=lambda t:-t[1])[:20])

if __name__=="__main__":
    (a,_),(b,c)=acquire(sys.argv[1])
    census(a,b,c)

from regroup296 import *
def sides(c):
    return [-x for x in c if x<0],[x for x in c if x>0]
class Ports(Tie):
    def __init__(self,path,G,C,w):
        self.w=w
        self.V=sum(1<<p for p,n in Counter(path.values()).items()if n>1)
        L=scc(G)[::-1]
        idx={v:k for k,row in enumerate(L)for v in row}
        self.files=[union(1<<path[x]for x in row)for row in L]
        self.base=max(x.bit_count()for x in self.files)
        downstream=[1<<k for k in range(len(L))]
        upstream=downstream.copy()
        for k,row in enumerate(L):
            for i in row:
                for j in G[i]:
                    assert idx[j]<=k
                    downstream[k]|=downstream[idx[j]]
        for k in range(len(L)-1,-1,-1):
            for i in L[k]:
                for j in G[i]:upstream[idx[j]]|=upstream[k]
        w.charge("projection",2*sum(map(len,G.values())))
        self.visit={p:0 for p in labels(self.V)}
        self.returning=self.visit.copy()
        self.next=self.visit.copy()
        for i,p in path.items():
            if p in self.visit:
                self.visit[p]|=downstream[idx[i]]
                self.returning[p]|=upstream[idx[i]]
        for c in C:
            a,b=sides(c)
            w.charge("sides",len(c))
            if len(c)==2:assert b[0]in G[a[0]];continue
            if len({path[x]for x in a})!=1 or len({path[x]for x in b})!=1:continue
            p,q=path[a[0]],path[b[0]]
            if len(a)==1:self.returning[q]|=upstream[idx[a[0]]]
            elif len(b)==1:self.visit[p]|=downstream[idx[b[0]]]
            else:self.next[p]|=1<<q
        for p in self.next:
            self.next[p]|=sum(1<<q for q in self.next if self.visit[p]&self.returning[q])
        w.charge("pairs",len(self.next)**2)
def direct(path,G,C,T,w):
    g={i:set(row)for i,row in G.items()}
    for c in C:
        a,b=sides(c)
        if all(len(z)==1 or len({path[i]for i in z})==1 and T>>path[z[0]]&1 for z in [a,b]):
            g[a[0]].add(b[0])
    w.charge("oracle",sum(map(len,G.values()))+len(path)+sum(map(len,C)))
    return full(path,g,T)[0]
def check297(path,G,C,x,cores,w,seed):
    f=Ports(path,G,C,w)
    rng=Random(seed)
    for T in [0,f.V,f.V^x,*cores,*[rng.getrandbits(1+max(path.values()))&f.V for _ in range(24)]]:
        assert direct(path,G,C,T,w)==f.eval(T)
        if T in cores:assert f.eval(T)>8
def main(folder):
    D,path,B,L,C=build(folder,Work())
    for name,rows in [('lex',L),('joint',C)]:
        w=Work()
        G=propagate(path,rows,w)
        w.charge("stored",sum(map(len,G.values())),200000)
        f=Ports(path,G,rows,w)
        print(name,"base",f.base,"all",f.eval(f.V),"old",f.eval(f.V^free291()))
        x,cores=master(f,8,w)
        check297(path,G,rows,x,cores,w,297)
        print("result",name,x.bit_count(),list(labels(x)),len(cores),w)
        if name=='joint':
            s,Y,M=substitute(path,rows,x)
            g=propagate(s,Y,w)
            print("reclosed",max(len({s[v]for v in row})for row in scc(g)))
if __name__=='__main__':main(sys.argv[1])

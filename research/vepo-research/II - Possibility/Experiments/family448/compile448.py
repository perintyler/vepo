from spelling_cost import Dictionary,Work,bits,subsets
from length411 import acquire
import sys
class Program:
    def __init__(self):
        self.nodes=[None,None]
        self.index={}
        self.L=Work()
    def add(self,key):
        self.L.charge("build",1)
        q=self.index.get(key)
        if q is not None:return q
        self.L.charge("program",1,500000)
        self.L.charge("edges",len(key[1]) if isinstance(key[0],int) else 0,2000000)
        q=len(self.nodes)
        self.nodes.append(key)
        self.index[key]=q
        return q
    def test(self,q,s):
        c=0
        while q>1:
            i,e=self.nodes[q]
            if type(i)==bytes:
                for j in e:
                    c+=1
                    if i[j]!=s[j]:return False,c
                return True,c
            c+=1
            q=next((v for b,v in e if b==s[i]),0)
        return bool(q),c

def position(t,d,r,free):
    if not r:return (free&-free).bit_length()-1
    return t.policy[d,r][1]

def tree(t,g,d,r,free):
    if not d:return 0
    if not free:return 1
    if not d&(d-1):
        s=t.words[d.bit_length()-1]
        order=[]
        while r:
            j=position(t,d,r,free)
            assert free>>j&1
            r&=t.columns[j][s[j]]
            free^=1<<j
            order.append(j)
        order.extend(b.bit_length()-1 for b in bits(free))
        return g.add((s,bytes(order)))
    i=position(t,d,r,free)
    assert free>>i&1
    arcs=tuple(sorted((b,tree(t,g,d&part,r&part,free^(1<<i))) for b,part in t.columns[i].items() if d&part))
    return g.add((i,arcs))

def prove(t,g,q,d,r,free):
    # Return total remaining weighted cost including positives.
    g.L.charge("verified",1)
    if q<=1:
        assert (not d if q==0 else not free and d.bit_count()==1)
        return 0
    i,e=g.nodes[q]
    if type(i)==bytes:
        assert d==t.index[i] and sum(1<<j for j in set(e))==free and len(e)==free.bit_count()
        charge=0
        for j in e:
            g.L.charge("tail_bytes",1)
            charge+=t.weight(r)
            r&=t.columns[j][i[j]]
        return charge
    assert free>>i&1 and len(e)==len(dict(e))
    expected={b for b,p in t.columns[i].items() if p&d}
    assert set(dict(e))==expected
    total=t.weight(r)
    for b,child in e:
        p=t.columns[i][b]
        assert child<q
        total+=prove(t,g,child,d&p,r&p,free^(1<<i))
    return total

def compile_length(t,g,verify=True):
    roots=[]
    for i,col in enumerate(t.columns):
        buckets={}
        free=((1<<t.n)-1)^(1<<i)
        expected={m:tab for m,tab in t.roots[i] if m}
        fixed=sum(tab[0] for m,tab in t.roots[i] if not m)
        for b,p in sorted(col.items()):
            o=p&t.optional
            f=p&t.fixed
            s=p&t.sample
            if not (f or o):continue
            g.L.charge("buckets",1)
            g.L.charge("entries",1<<o.bit_count(),2000000)
            row={}
            for x in subsets(o):
                d=f|x
                q=tree(t,g,d,s&~d,free)
                value=(t.n-1)*t.weight(d)+t.negative_cost(d,s&~d)
                if o:assert value==expected.get(o,{}).get(x,0)
                else:fixed-=value
                if verify:assert value==prove(t,g,q,d,s,free)
                row[x]=(value,q)
            buckets[b]=o,row
        assert fixed==0
        roots.append(buckets)
    return roots

def choose(t,roots,d):
    if not d:return 0,None
    return min((t.mass+sum(tab[d&m][0] for m,tab in terms.values()),i) for i,terms in enumerate(roots))
def run(t,roots,d,g,s):
    cost,i=choose(t,roots,d)
    if i is None or s[i] not in roots[i]:return False,int(i is not None)
    m,tab=roots[i][s[i]]
    found,c=g.test(tab[d&m][1],s)
    return found,c+1
def main():
    (a,_),(b,B)=acquire(sys.argv[1])
    g=Program()
    L=Work()
    for n in sorted(a.keys()|b.keys()):
        t=Dictionary(n,a[n],b[n],B[n],L)
        roots=compile_length(t,g)
        for d in [t.old,t.new]:
            assert choose(t,roots,d)==t.choose(d)
        if n%10==0:print("length",n,dict(g.L),flush=True)
    print("done",dict(g.L),dict(L))
if __name__=="__main__":main()

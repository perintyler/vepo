from spelling_cost import Dictionary,Work,bits,subsets
from random import Random
from length411 import acquire
import sys

class Horizon:
    def __init__(self,t,L):
        self.t=t
        self.L=L
        self.memo={}
        self.one={}
    def options(self,d,r):
        for i,col in enumerate(self.t.columns):
            self.L.charge("classes",len(col))
            seq=[(d&m,r&m) for m in col.values() if d&m and r&m]
            if seq==[(d,r)]:continue
            lower=self.t.weight(sum(y for x,y in seq))
            yield lower,i,seq
            if not seq:break

    def shallow(self,d,r):
        if not d or not r:return 0
        if (d,r) not in self.one:
            self.L.charge("shallow",1,200000)
            self.one[d,r]=self.t.weight(r)+min(self.options(d,r))[0]
        return self.one[d,r]
    def actual(self,d,r):
        if not d or not r:return 0
        if (d,r) not in self.memo:
            self.L.charge("policy",1,200000)
            options=list(self.options(d,r))
            base=self.t.weight(r)
            self.one[d,r]=base+min(options)[0]
            best=(float("inf"),)
            for lower,i,seq in sorted(options):
                if (lower,i)>=best[:2]:break
                estimate=sum(self.shallow(x,y) for x,y in seq)
                best=min(best,(estimate,i,seq))
            self.memo[d,r]=base+sum(self.actual(x,y) for x,y in best[-1])
        return self.memo[d,r]

    def curves(self):
        t=self.t
        result=[[] for _ in t.columns]
        for i,col in enumerate(t.columns):
            for p in col.values():
                m=t.optional&p
                f=t.fixed&p
                r=t.sample&p
                if not (f or m) or not r:continue
                vals={}
                self.L.charge("rows",1<<m.bit_count(),2000000)
                for x in subsets(m):
                    d=f|x
                    neg=r&~d
                    pos=(t.n-1)*t.weight(d)
                    h=self.actual(d,neg)
                    y=self.shallow(d,neg)
                    z=t.negative_cost(d,neg)
                    assert y<=z<=h
                    vals[x]=(pos+y,pos+z,pos+h)
                result[i].append((m,vals))
        return result

def gap(t,rows,d,L):
    if not d:return 0
    neg=t.sample&~d
    if not neg:return 0
    full=d|neg
    opt=best=None
    L.charge("visits",sum(map(len,rows)))
    for i,row in enumerate(rows):
        if any(not full&~p for p in t.columns[i].values()):continue
        s=v=h=0
        for m,tab in row:
            a,b,c=tab[d&m]
            s+=a
            v+=b
            h+=c
        opt=min(opt,v) if opt is not None else v
        if best is None or s<best[0]:best=(s,h)
    assert opt+ t.mass==t.choose(d)[0]
    return best[1]-opt
def ceiling(rows):
    return [sum(max(z-x for x,y,z in tab.values()) for m,tab in row) for row in rows]
def main():
    (a,_),(b,B)=acquire(sys.argv[1])
    W=Work()
    L=Work()
    r=Random(454)
    total=0
    actual=0
    for n in sorted(a.keys()|b.keys()):
        t=Dictionary(n,a[n],b[n],B[n],W)
        rows=Horizon(t,L).curves()
        upper=ceiling(rows)
        if max(upper):
            total+=max(upper)
            masks=[t.old,t.new]+[t.fixed|(r.getrandbits(t.optional.bit_length())&t.optional) for _ in range(256)]
            values=[gap(t,rows,d,L) for d in masks]
            assert max(values)<=max(upper)
            actual+=max(values)
            print("length",n,"bound",max(upper),"active",sum(bool(i) for i in upper),"hits",sum(z>0 for z in values),max(values),values[:2],flush=True)
    print("range",actual,total,dict(W),dict(L))
if __name__=="__main__":main()

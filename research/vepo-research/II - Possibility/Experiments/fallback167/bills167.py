from fallback167 import *
D=Path(__file__).parent
def graphs():
    for line in (D/'first.log').read_text().splitlines():
        if line.startswith('graph'):
            _,t,c=line.split()
            n,paths,rows=json.loads(c)
            yield t,n,paths,rows
if __name__=='__main__':
    for t,n,paths,rows in graphs():
        w=Work()
        shared,old,new,loose=[polynomial(n,terms) for terms in (rows,[(c,a,a) for c,a,b in rows],[(c,b,b) for c,a,b in rows],[(c,a&b,a&b) for c,a,b in rows])]
        coh=[Fraction(z-u,comb(n,i)) for i,(z,u) in enumerate(zip(shared,loose))]
        r=coh.index(max(coh))
        active=[(c,a,b) for c,a,b in rows if a and b and c]
        print(t,'max coherence',r,round(float(coh[r]),3),'full %',100-100*shared[n]/min(old[n],new[n]),'terms',len(active),'mixed',sum(bool(a&~b and b&~a) for c,a,b in active))
        assert all(0<=h<=s<=min(a,b) for h,s,a,b in zip(loose,shared,old,new))

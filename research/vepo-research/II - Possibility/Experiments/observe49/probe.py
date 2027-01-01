from z import *
from real import triples,compile_family,lines
from count import prepare,Solver
from synthesis import _group
import count,json
from split import Split
class Capture(Split):
    def split(self,q,t,depth=0):
        out=super().split(q,t,depth)
        if depth==0: parts.append([sum(b for b,_ in seq) for seq,_ in out])
        return out
count.Split=Capture
radii=[0,1,2,3,4,8,16,32]
for name,a,b,t in triples():
    print(name,flush=True)
    f=compile_family(a,b)
    parts=[]
    root=Solver().solve(*prepare(f,t))
    post=postorder(root)
    work=Counter()
    report=[]
    samples=0
    for (p,q),segs in zip(_group(f,t).items(),parts,strict=True):
        mask=sum(bit for bit,words in q)
        if not mask: continue
        assert sum(segs)==mask
        z=Z(work)
        k=z.project(post,mask)
        old=len(a.get(p,b''))
        delta={bit:sum(map(len,ws[1]))-sum(map(len,ws[0])) for bit,ws in q if bit}
        (tot,out),tab=z.spectrum(k,delta)
        vals=[]
        c=y=union=0
        both=-1
        for s in range(33):
            m,d,u,v=out.get(s,(0,0,0,-1))
            union|=u
            both&=v
            c+=m
            y+=d+old*m
            if s in radii: vals.append([c,y,1<<(union^both).bit_count()])
        if samples<20:
            for s in sorted({0,max(out)}):
                if samples>=20: break
                x=z.read(k,tab,s,out[s][0]-1)
                buf=b''.join(row for bit,words in q for row in words[bool(x&bit)])
                assert len(buf)==old+sum(v for bit,v in delta.items() if bit&x)
                samples+=1
        # Product of local projection cardinalities, over-approximating correlations.
        bounds=[1]*len(radii)
        for seg in segs:
            if not seg: continue
            if seg.bit_count()==1:
                u=0; v=-1
                for i,r in enumerate(radii):
                    for s in range(0 if i==0 else radii[i-1]+1,r+1):
                        _,_,o,h=out.get(s,(0,0,0,-1))
                        u|=o; v&=h
                    bounds[i]*=1+int(bool((u^v)&seg))
            else:
                w=Z(work)
                j=w.project(post,seg)
                data=w.spectrum(j,{})[0][1]
                for i,r in enumerate(radii): bounds[i]*=sum(v[0] for s,v in data.items() if s<=r)
        for v,limit in zip(vals,bounds):
            assert v[0]<=limit<=v[2]
            v.append(limit)
        report.append([p,mask.bit_count(),tot,vals])
    print(name,len(report),work,samples,flush=True)
    for i,r in enumerate(radii):
        row=[v[-1][i] for v in report]
        print(r,'sum max bytes bits seg',sum(v[0] for v in row),max(v[0] for v in row),*(sum(v[j] for v in row) for j in (1,2,3)),flush=True)
    print('detail',json.dumps(report),flush=True)

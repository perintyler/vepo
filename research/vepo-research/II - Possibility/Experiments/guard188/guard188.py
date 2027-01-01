from single187 import *
def kernels():
    for line in (Path(__file__).parent.parent/'singleton187'/'first.log').read_text().splitlines():
        if line.startswith('graph'):
            _,t,d=line.split()
            roots,A=json.loads(d)
            yield t,roots,A
def greedy(R,w):
    m=0
    while R:
        ids=Counter()
        for s in R:
            w.charge('greedy',s.bit_count())
            ids.update(bits(s))
        i=max(ids,key=lambda j:(ids[j],-j))
        m|=i
        R=[s for s in R if not i&s]
    return m
def study():
    for t,roots,A in kernels():
        w=Work()
        conditional=[r for r in A if r[0]!=r[1]]
        lower=[q for r in conditional for q in r[2:4]]
        upper=[r[1] for r in conditional]
        if 0 in lower:
            print(t,"impossible")
            continue
        lo=hit(lower,w)
        h=hit(upper,w) if not 0 in upper else None
        def fmt(v):return (v[0],v[1],[i for i,r in enumerate(roots) if v[2]&r]) if v else None
        print(t,len(conditional),len(reduced(lower,w)),fmt(lo),fmt(h),int(all(lo[2]&r for r in upper)),greedy(lower,w).bit_count(),greedy(upper,w).bit_count() if h else '-',dict(w),flush=True)
if __name__=='__main__':study()

from lines535 import *
from canonical532 import *
from fixed533 import conditions
from split529 import inputs
from sub528 import forget2
from source_ordinal import Atlas,read_snapshot,REFS
def main():
    S,F,d,V=derive()
    w=Work()
    steps,live=plan(S,F,d,V,w,True)
    assert not live
    rows=conditions(d,V,steps)
    O,C=inputs(True)
    assert O==S
    R,archive=forget2(set(data()[0])-O,C,w)
    assert R==F
    old,new=map(read_snapshot,REFS)
    atlas=Atlas(old,new)
    cap=Work()
    for stream in atlas.streams:
        if not any(g for g,b in stream):continue
        m=sum(b.count(b'\n') for g,b in stream)
        k=(m+64)//64
        cap.charge('pattern',m*k)
        cap.charge('chunks',len(stream)*k)
        cap['largest']=max(cap['largest'],m*k)
    print('cap',dict(cap))
    rng=Random(534)
    cases=[dict.fromkeys(atlas.ids,x) for x in [False,True]]
    for k in [10**12,rng.randrange(atlas.total)]:
        m=atlas.select(k)
        assert atlas.rank(m)==k
        cases.append(m)
    for g in cases:
        u=Work()
        image=observe(atlas.paths,atlas.materialize(g),u)
        x,h=invert(atlas,image,S,rows,archive,u)
        assert normalize(d,V,steps,{i:g[i] for i in S})==x
        assert lift(atlas,x,archive)==h
        print(len(image),len(x),sum(g.values()),sum(h.values()),dict(u))
        for name in ['junk','edit','absent']:
            probe=image.copy()
            if name=='junk':probe['bad']=b'x'
            elif name=='edit':probe[next(iter(probe))]+=b'\x00'
            else:probe.pop(next(p for p in probe if ROOT.fullmatch(p)))
            try:invert(atlas,probe,S,rows,archive,Work())
            except ValueError:pass
            else:raise AssertionError(name)
    print(dict(w),dict(atlas.build))
if __name__=='__main__':main()

"""Independent graph with comparable old sites and one hidden deletion."""
from historysharp_ratio_control import graphs
from historyboth_entry_control import view
from historysingle_raw_control import possible


def compare(w):
    labels=list(dict.fromkeys(w))
    r=len(labels)
    hi,lo=graphs(r-1,1)
    path=[0,*range(200,200+4*r*r),1]
    extra=list(zip(path,path[1:]))
    assert max(x for edge in hi for x in edge)<200 and max(path)<10000
    hi+=extra
    lo+=extra
    child={x:i+10000 for i,x in enumerate(labels)}
    q=list(map(child.get,w))
    rows=[(i,int(i==10000)) for i in child.values()]
    a,b=view(hi+rows,q),view(lo+rows,q)
    assert a[0]==b[0] and a[2]==2 and b[2]==3
    if not possible(w):
        assert a[1]==b[1]
        for j in range(r):
            old=[rows[j][1] if x==rows[j][0] else x for x in q]
            keep=rows[:j]+rows[j+1:]
            assert view(hi+keep,old)==view(lo+keep,old)
    return a,b


def run(where,build=False):
    for r in range(3,13):
        compare([0]+list(range(r)))
    compare([0,0,0,0,1,2,2,2,2])
    x,y=compare([0,1,2]*2)
    assert x[1]!=y[1]
    print("11 full-width cases and one raw-realizable pattern with both picks changing")

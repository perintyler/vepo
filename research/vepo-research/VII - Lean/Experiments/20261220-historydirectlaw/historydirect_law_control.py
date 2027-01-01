"""Detect incorrect transfer by dropping the injectivity or the raw-source requirement."""
from itertools import permutations
from historydirect_menu_control import examples,observe
from historyatomic_face_control import matches


def run(where,build=False):
    pair=[0,1]
    repeat=[0,0,1]
    triple=[0,1,2]
    (_,c,h,g),(_,d,x,y)=examples(where,[pair,repeat])
    assert matches(repeat,pair)
    for a,b in [(0,1),(1,0)]:
        assert observe(h,[a,a,b])==observe(g,[a,a,b])
    assert observe(h,pair)!=observe(g,pair)
    assert matches(triple,repeat)
    for j in [3,4,5]:
        # Use site names above the largest endpoint in the row tables.
        fresh=j+50
        x[fresh]=y[fresh]={fresh:0}
    for u in permutations(x,3):
        assert observe(x,u)==observe(y,u)
    assert observe(x,repeat)!=observe(y,repeat)
    for z in [x,y]:
        for tip,i in enumerate(repeat,100):
            z[tip]={tip:0}|{j:n+1 for j,n in z[i].items()}
    assert observe(x,[100,101,102])!=observe(y,[100,101,102])
    print("deduplication and merging both give false positives, unary triple exposed")

"""Check the exact shift and the resulting winner on the unreduced target."""
from historypadding_split_control import examples,reduced
from historyacyclic_image_control import dags
from forkexit_family_control import observe


def verify(g,w,test):
    v,e,tips=test
    top,_,a=observe(g+e,v)
    b=observe(g,reduced(w))[1]
    c=observe(g,w)[1]
    assert top==tips and a==(None if b is None else (b[0]+len(e),b[1]))
    assert (a is None and c is None) or (a is not None and c is not None and a[1]==c[1])
    return a is None


def run(where,build=False):
    n=absent=0
    for _,_,w,test in examples():
        if test is None:
            continue
        for g in dags():
            absent+=int(verify(g,w,test))
            n+=1
    print(n,"shift and proportional winner checks,",absent,"absent")

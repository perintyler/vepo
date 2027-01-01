from alignment_control import search,profile
from itertools import product
def candidates():
    return {(g,h,d) for g,h,d in product(range(-1,4),range(-1,4),range(-3,2))
            if -1<=g+d<=3 and -1<=h+d<=3}
def family():
    states,_,_=search()
    f={}
    for state,t in states.items():
        a,b,c,e=profile(state)
        f.setdefault((b-a,c-a,e+a-b-c),t)
    print("missing",sorted(candidates()-f.keys()))
    print("extra",sorted(f.keys()-candidates()))
    print("long",[(k,t) for k,t in f.items() if len(t)>=7])
    return f
if __name__=="__main__":family()

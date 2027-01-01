from multi695 import *
from itertools import combinations
def run():
    p,doc=instance()
    x=p.witness(p.anchor)
    for I in [{79,316,366,1653},{79,316,366},{290,300,301},{1952,1953},{1719,1961},{1932,1963}]:
        z=toggle(x,I)
        if not valid(z,p.base):
            print('invalid',sorted(I));continue
        delta=labels(z,p.obs)^p.active
        goal=predict(p,frozenset(delta),len(I))
        front=ImageFront(z,p.base,p.final,p.callers,p.chunks)
        actual=set(front.effects())
        print('case',sorted(I),actual==goal,sorted(c for c,d in goal),sorted((c,sorted(d-p.paid)) for c,d in actual)[:5])
    F={(-1,3),(-2,3)}
    K=[(str(i),(TRUE,i),n) for i,n in [(1,2),(2,2),(3,3)]]
    for I in [{1},{2},{1,2}]:
        x={i:i in I for i in [1,2,3]}
        actual=set(ImageFront(x,set(),F,{},K).effects())
        assert actual==({((1,3,1),frozenset({2}))} if len(I)==2 else {((1,2,1),frozenset(i-1 for i in I))})
        print('tiny',sorted(I),sorted(actual))
if __name__=='__main__':run()

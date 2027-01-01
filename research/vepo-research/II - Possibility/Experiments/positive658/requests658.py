from signal657 import *
from caller_projection import Projection,refine
from products import bits

def losses(V,B,T,G,D,w):
    base=sorted(B|set(G)|{(-1,),(-2,)})
    weak=Projection(V,base,D)
    strong=Projection(V,sorted(set(base)|T),D)
    groups,weights,A,C=refine(weak,strong)
    choices=defaultdict(list)
    for j,b in sorted(groups.items()):choices[b].append(j)
    blocked=[]
    for edge in C:
        w.charge('subset',len(A))
        if any(a&edge==a for a in A):continue
        blocked.append(edge)
    return weak,strong,choices,A,C,blocked

if __name__=="__main__":
    for p,V,B,T,G,D,K,plan in problems():
        w=Work()
        weak,strong,choices,A,C,lost=losses(V,B,T,G,D,w)
        print('lost',p,len(T),len(choices),len(A),len(C),len(lost),Counter(e.bit_count() for e in lost))
        print('examples',[[choices[b][:4] for b in bits(e)] for e in lost[:5]])
        print('work',dict(w),dict(weak.work),dict(strong.work))

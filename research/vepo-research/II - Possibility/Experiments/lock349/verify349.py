from width348 import records
from visit_proof import components
from order_blocks import Work
def verify(V,C,X,Y):
    for state in (X,Y):
        assert all(any((abs(x)in state)==(x>0)for x in c)for c in C)
        assert state<=set(range(1,len(V)+1))
    graph={i:set()for i in X^Y}
    for c in C:
        if any(abs(i)not in graph and (abs(i)in X)==(i>0)for i in c):continue
        A=[abs(i)for i in c if abs(i)in graph and (abs(i)in X)==(i>0)]
        B=[abs(i)for i in c if abs(i)in graph and (abs(i)in Y)==(i>0)]
        assert A and B
        if len(A)==len(B)==1:graph[A[0]].add(B[0])
    return max((len({V[i-1]for i in row}),sorted(row))for row in components(graph,Work()))

"""Old DAGs with minimum distinguishing arity k^(Theta(k))."""
from itertools import product
from mono import World


def family(k,m):
    assert k>=2 and m>=3
    # rivals 0..k-1, special u=k, tips k+1..2k
    g={i:[] for i in range(2*k+1)}
    def route(sources,targets,length):
        # One entry edge per source followed by length-2 shared chain
        # edges and one edge to the selected target.
        sources,targets=list(sources),list(targets)
        assert sources and targets and set(sources)!=set(range(k))
        begin=len(g)
        for j in sources:
            g[k+1+j].append(begin)
        for t in range(begin,begin+length-2):
            g[t]=[t+1]
        g[begin+length-2]=targets
    for j in range(1,k):
        g[k+1+j].append(j-1)
    for bit in range((k-1).bit_length()):
        for value in [0,1]:
            sources=[j for j in range(k) if j>>bit&1==value]
            targets=[j for j in range(k) if j>>bit&1!=value]
            route(sources,targets,m)
    for parity in [0,1]:
        part=range(parity,k,2)
        route(part,range(k),m+1)
        route(part,[k],m)
    return World(g,dict.fromkeys(g,0)),list(range(k+1,2*k+1))


def verify(k,m,enumerate_small=False):
    world,I=family(k,m)
    rows=[world.distances(x) for x in I]
    common=[i for i in world.parents if all(row[i]<float('inf') for row in rows)]
    assert common==list(range(k+1))
    for j,row in enumerate(rows):
        assert row[k]==m
        for i in range(k):
            assert row[i]==(m+1 if i==j else 1 if j==i+1 else m)
    x=[1]
    for _ in range(k-1):
        x.append((m-1)*x[-1]+1)
    x=x[::-1]
    def margin(counts):
        return min(sum(w*(row[i]-row[k]) for w,row in zip(counts,rows))
                   for i in range(k))
    assert margin(x)==1
    tested=0
    if enumerate_small:
        # Count lower bounds in a bounded box, even when minimum is outside.
        for trial in product(range(6),repeat=k):
            tested+=1
            assert (margin(trial)>0)==(trial[-1]>0 and all(
                trial[i]>(m-1)*trial[i+1] for i in range(k-1)))
            if margin(trial)>0:
                assert all(a>=b for a,b in zip(trial,x))
    print(k,m,len(world.parents),sum(map(len,world.parents.values())),sum(x).bit_length(),
          str(sum(x)) if k<=16 else '-',tested)

if __name__=='__main__':
    print('k m vertices arcs arity_bits arity_if_small count_vectors')
    for k in (2,3,4,5,8,16,32,64,128,256):
        verify(k,max(3,k//(k-1).bit_length()),k<=5)

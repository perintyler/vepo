"""Direct graph witnesses with a designated center and two competing sites."""
from historyboth_entry_control import view


def graphs(a,b):
    length=1+max(a,b)
    edges=[]
    label=5
    for dst,shift in [(2,0),(3,1),(4,-1)]:
        for src,cost in enumerate([length+b*shift,length-a*shift]):
            path=[src,*range(label,label+cost-1),dst]
            label+=cost-1
            edges.extend(zip(path,path[1:]))
    return edges,edges[1:]


def run(where,build=False):
    cases=hits=0
    for a,b in [(2,3),(2,5),(3,5),(3,7),(2,4)]:
        h,g=graphs(a,b)
        for n in range(1,13):
            for x in range(n+1):
                w=[0]*x+[1]*(n-x)
                y,z=view(h,w),view(g,w)
                assert y[0]==z[0] and y[2]==z[2]
                assert (y[1]!=z[1])==(b*x==a*(n-x))
                hits+=int(y!=z)
                cases+=1
    assert view(h,[0,1,1])!=view(g,[0,1,1])
    print(cases,"raw comparisons,",hits,"distinctions, including a compressed 2 to 4 ratio")

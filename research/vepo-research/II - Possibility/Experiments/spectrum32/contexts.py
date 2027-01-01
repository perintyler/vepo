import sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'joint31'))
from topology import instances,graph,_bits
from real import value,components
def frozen():
    return next((f,g,off) for tag,f,g,off in instances() if tag=='frozen')
if __name__=='__main__':
    f,g,off=frozen()
    part,arcs,b=graph(g,f,off)
    edges=[(-i-1,j+1) for i,j in arcs]
    for group in components(edges,(1<<len(part))-1):
        print(group.bit_count(),[(i,value(part[i],g),part[i].bit_count()) for i in _bits(group)],[(i,j) for i,j in arcs if group>>i&1])

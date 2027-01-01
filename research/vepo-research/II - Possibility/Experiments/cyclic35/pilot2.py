from pathlib import Path
import sys
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'joint31'))
from topology import instances,graph,order
from balanced import Budget,reduce_graph

def solve(f,g,off,b):
    part,arcs,work=graph(g,f,off)
    steps=order(len(part),arcs,work)
    return reduce_graph(g,part,arcs,steps,b)
if __name__=='__main__':
    for tag,f,g,off in instances():
        b=Budget()
        try:
            core,isolates=solve(f,g,off,b)
            print(tag,len(core),max(len(x.losses) for x in core),len(isolates),b)
        except OverflowError as e: print('abstain',tag,e,b)

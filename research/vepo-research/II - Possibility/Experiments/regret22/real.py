from preference import Preferences
import sys,ast,csv
from pathlib import Path
from itertools import product
folder=Path(__file__).resolve().parent.parent
sys.path.append(str(folder/'sensitivity18'))
from inputs import source
from closure import ranked

def data():
    n,r,e=source(sys.argv[1])
    row=[row for row in (folder/'ancestor20'/'sift.txt').read_text().splitlines() if row.startswith('sift ')][-1]
    seq=ast.literal_eval(row[row.index('['):])
    return n,r,e,seq
if __name__=='__main__':
    n,r,e,seq=data()
    compiler=Preferences(n,r,seq)
    print('base',compiler.base_nodes,compiler.base_calls,flush=True)
    prev={(int(i),int(j)):int(c) for i,j,c,*_ in list(csv.reader((folder/'ancestor20'/'pairs.csv').open()))[1:]}
    total=0
    for a,b in list(e)+[(-46,7),(-54,46),(-58,7),(0,0)]:
        if total+4000000>20000000: print('stop before',a,b); break
        cubes=[(a,),(b,)] if a else [tuple(q*i for pair,q in zip([(17,19),(57,59),(63,65)],signs) for i in pair) for signs in product((-1,1),repeat=3)]
        try:
            hist=compiler.loss(cubes)
            ties=prev[-a,b]-((1<<n)-hist.get(0,0)) if a else None
            if a: assert ties>=0
            else: assert hist=={0:16673272951129558220800,1:34255033856643446079488,2:21105662794865261412352,3:3523894123276057706496}
            print(a,b,hist,'ties',ties,compiler.last_work,flush=True)
        except OverflowError as ex:
            print(a,b,'capped',ex,compiler.last_work,flush=True)
        total+=compiler.last_work['calls']+compiler.last_work['transitions']
    print('total',total)

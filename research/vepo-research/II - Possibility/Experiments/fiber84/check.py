from pathlib import Path
import sys
base=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(base/'dictionary83'))
from curves import *
rawlow,rawhigh,top,bottom,rawP=json.loads((base/'dictionary83/10000.json').read_text())
lo={aspart(x):w for x,w in rawlow}
hi={aspart(x):w for x,w in rawhigh}
P=aspart(rawP)
if __name__=='__main__':
    print('P',P)
    for arms in [lo,hi]:
        print('nonP',[(v,size(t),[(i,z) for i,z in enumerate(t) if len(z)>1]) for t,v in arms.items() if not finer(t,P) and size(t)>1])
        print('other',[(size(t),w,[(i,x) for i,(x,y) in enumerate(zip(t,P)) if x!=y]) for t,w in arms.items() if t!=P and finer(t,P)])

from contexts import frozen
from forest import *
from dataclasses import asdict
from math import log2
from pathlib import Path
import json,sys
f,g,off=frozen()
rows=[]
for axis,mode in [('any','match'),('any','quantile'),('scc','match'),('raw','match'),('any','exactkey')]:
    b=Budget(mode)
    try:
        profile=forest(g,f,off,b,axis)
        print('profiles',axis,mode,len(profile),sum(map(len,profile.values())),max(map(len,profile.values())))
        for t in (7619,6349,8381):
            count,p=choose(profile,t,b)
            print(t,count,log2(count),len(p.w),p.center2()-2*t)
            if axis=='any' and mode=='match':
                rows.append([t,count,asdict(p)])
    except OverflowError as e: print('abstain',axis,mode,e)
    print(b)
Path(sys.argv[2]).write_text(json.dumps(rows)+'\n')

from pathlib import Path
import sys
base=Path(__file__).resolve().parent.parent
sys.path.append(str(base/'reach79'))
from dynamic import *
def impacts(data,fan):
    names,rows=extract(data,fan)
    rev={n:0 for n in rows}
    for n,table in rows.items():
        for opts in table.values():
            for b in bits(opts[0][1]):rev[b]|=n
    stats=Counter()
    back=closure(rev,stats)
    var=[p for p,d in enumerate(data[1]) if d>1]
    fine={p:[0]*data[1][p].bit_count() for p in var}
    coarse={p:[0]*data[1][p].bit_count() for p in var}
    for n,table in rows.items():
        for p,opts in table.items():
            if p not in fine:continue
            for i in range(1,len(opts)):
                if opts[i][0]!=opts[0][0]:fine[p][i]|=back[n]
                coarse[p][i]|=back[n]
    return names,rows,var,list(fine.values()),list(coarse.values()),stats
def union(row):
    m=0
    for v in row:m|=v
    return m
if __name__=='__main__':
    data=load(Path(sys.argv[1]))
    for fan in (1,10000):
        names,rows,var,f,c,w=impacts(data,fan)
        print(fan,len(names),w)
        print('lists',[(i,len(t),len(set(t)),union(t).bit_count(),union(s).bit_count()) for i,(t,s) in enumerate(zip(f,c))])
        Path(sys.argv[2],str(fan)+'.json').write_text(json.dumps([len(names),f,c]))

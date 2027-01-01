from check import *
from relation import reverse
src=Path(sys.argv[1])
data=load(src)
names,rows=extract(data,10000)
var=[i for i,x in enumerate(data[1]) if x>1]
q=var[3]
assert data[1][q]==127
watch=[names.index(n.encode()) for n in ['qa_queue_strict_partial_accept_and_clean_'+suffix for suffix in ['batch','land']]]
for x in range(7):
    r={t:{p:(v if p!=q else [v[x]]*7) for p,v in parts.items()} for t,parts in rows.items()}
    low,high=reverse(r,Counter())
    for j in watch:
        out=[]
        for graph in [low,high]:
            changes=defaultdict(list)
            for n,v in rows.items():
                if graph[n]>>j&1:
                    for i,vals in v.items():
                        if i not in var or i==q:continue
                        groups=defaultdict(int)
                        for k,(y,e) in enumerate(vals):groups[y]|=1<<k
                        if len(groups)>1:changes[i].extend(groups.values())
            t=tuple(split(data[1][p],changes[p]) for p in var)
            out.append((size(t),finer(t,P)))
        print(x,names[j],out,rows[1<<j][q][x][0])

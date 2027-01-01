from pathlib import Path
from collections import Counter
from math import prod
import ast
t=Counter()
for line in Path(__file__).with_name('scope.log').read_text().splitlines():
    if line.startswith("work "):continue
    tag="holes" if " holes " in line else "all"
    if tag=="holes":continue
    a,b=line.split(" "+tag+" ")
    if a.startswith("input "):
        key=a[6:]
        n,k,d,sp=b.split(' ',3)
        ids=ast.literal_eval(sp)
        c=Counter(ids)
        print(key,n,k,'dense/gap',sum(v for i,v in c.items() if i&(i+1)==0),sum(v for i,v in c.items() if i&(i+1)),list((i.bit_length()-1,v) for i,v in c.items() if i&(i+1))[:15])
    elif a.startswith('unknown'):t[b]+=1
    elif a.startswith('opt'):
        q,best,ways,total,greedy,states=map(int,b.split())
        print('solved',key,q,best,greedy,states,len(str(total)),len(str(ways)))
        t['solved']+=1
        t['better']+=int(best<greedy)
        t['greedy']+=greedy
        t['best']+=best
print(dict(t))

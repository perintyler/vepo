from syntax355 import *
from line_edits import _HEAD,_USE,_lines
P,V,S,C,novel=reconstruct()
heads=defaultdict(list);uses=defaultdict(list)
for p,row in enumerate(S):
    for g,b in row:
        for j,line in enumerate(_lines(b)):
            pos={m.start(1)for m in _HEAD.finditer(line)}
            for m in _USE.finditer(line):
                d=heads if m.start(1)in pos else uses
                d[m[1]].append((g,p,j,line))
for n,sites in heads.items():
    if any(abs(g)in {1020,2024} for g,p,j,s in sites) and len(sites)<=2:
        print("name",n,sites)
        print("uses",len(uses[n]),sorted(uses[n],key=lambda r:abs(r[0]))[:4])
for i in (105,180):print(i,P[i])

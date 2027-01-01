import ast
from pathlib import Path
rows=[]
for s in (Path(__file__).parent/'main.log').read_text().splitlines():
    if s.startswith("pair "):
        k,d,n,q=s.split(" ",4)[1:]
        rows.append((int(n),ast.literal_eval(q.rsplit(" ",2)[0])))
assert len(rows)==24
for sample in (rows,rows[4:]):
    for j in range(4):
        print(len(sample),j,sum(c[j][0]for n,c in sample),sum(c[j][1]for n,c in sample),sum(c[j][0]==(n+7)//8 for n,c in sample),sum(c[j][1]==n for n,c in sample))

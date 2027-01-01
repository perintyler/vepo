from pathlib import Path
import ast
for p in sorted(Path(__file__).parent.glob('*.log')):
    for row in p.read_text().splitlines():
        if row.startswith('setup '):n=int(row.split()[3])
        if row.startswith('result '):
            charges=ast.literal_eval(row[row.index('{'):row.index('}')+1])
            block=ast.literal_eval(row[row.index('['):])[0]['block']
        if row.startswith('curve '):
            r=ast.literal_eval(row[row.index('['):])
            def slope(x,y):
                return x[1]-y[1],y[0]-x[0]
            for x,y,z in zip(r,r[1:],r[2:]):
                a,b=slope(x,y)
                c,d=slope(y,z)
                assert a*d>b*c>0
            print(p.stem,len(r),[x for x,h in r])
            print('split scans',charges['pairs']+2*block,'full dichotomic implied',block*(2*len(r)-1))
            print('largest chord gap',max((h-k)/n for (_,h),(_,k) in zip(r,r[1:])))

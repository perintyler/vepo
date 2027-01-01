import json,zlib,ast
from pathlib import Path
a=json.loads(zlib.decompress(Path('../obligations11/02hunk.z').read_bytes()))['answers']
checks=0
for line in Path('large.txt').read_text().splitlines():
    if line.startswith('total ') and checks==0:
        v=int(line.split()[1])
        for i in range(1,1391):
            assert v==a[str(i)][0]+a[str(-i)][0]
            checks+=1
    if line.startswith('coeff '):
        coeff=ast.literal_eval(line[6:])
        print('at minimum through +4',coeff[:5],'sum',sum(n for s,n in coeff if s<=coeff[0][0]+4))
assert checks==1390
print('prior independent totals',checks)

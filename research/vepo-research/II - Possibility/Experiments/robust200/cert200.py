from pathlib import Path
import re,ast
from fractions import Fraction
D=Path(__file__).parent
for line in (D/'first.log').read_text().splitlines():
    if line[0].isdigit():
        L=re.sub(r'Fraction\((\d+), (\d+)\)',r'(\1,\2)',line[4:])
        n,r,k,z,a,b,(u,v),flag,_,(_,_,span)=ast.literal_eval(L)
        f=Fraction(u,v)
        assert span<n*f and r==a*n and r<b
        print(line[:3],f,a,b//n,float(f-Fraction(span,n)))
print('021',6,6,12,6-(894378800024156922368-818183314416305715712)/29201850157265588224)

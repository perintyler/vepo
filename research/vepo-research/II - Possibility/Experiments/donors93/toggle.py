from probe import *
from high import sub
_,_,var=json.loads((base/'whole87/021B.json').read_bytes())
for tup in json.loads((Path(sys.argv[1])/'witness.json').read_bytes()):
    name,i,y,A,B=tup
    if B.bit_count()<=A.bit_count():continue
    print(name,i)
    print([(k.bit_length(),p,y&k!=0) for p,k in var.items() if k&(A^B)])
    for bit in bits(A&~B):
        z=y^bit
        v=d.value(z,a)
        print(bit.bit_length(),(B&~v).bit_count(),[t.bit_length() for t in bits(B&~v)])
    print(Counter((B&~d.value(y^t,a)).bit_count() for t in sub(A&~B)))
# Sol's three-bit control
rows=['001','010','101','111']
assert len({x[:2] for x in rows})==len({x[2]+(x[0]+(x[1] if x[0]=='1' else '') if x[2]=='1' else '') for x in rows})==4

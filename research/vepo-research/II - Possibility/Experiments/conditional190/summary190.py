import ast
from pathlib import Path
tot=proved=loss=0
for line in Path(__file__).with_name("first.log").read_text().splitlines():
    t,c,p=line.split(maxsplit=2)
    c=int(c)
    p,data=p.split(']')
    v,u=[x[0] for x in ast.literal_eval(p+']')]
    n,k,unstable,b,h=map(int,data.split()[:5])
    tot+=n
    proved+=k
    loss+=((max(v,u)-1).bit_length()<(c-1).bit_length())
    print(t,n-k,(c-1).bit_length(),(v-1).bit_length(),(u-1).bit_length(),b,h)
print(tot,proved,loss)

from source import *
from circuit import *
import sys
def run(base,a,b,whole):
    idx=json.loads(Path('sources.json').read_text())
    old,new=[fetch(idx,base,pins[i]) for i in (a,b)]
    blocks,gains=make(old,new,whole)
    f,d=discover(blocks)
    c=Circuit()
    print(a,b,whole,len(gains),len(support(f)),len(f),sorted([len(support(g)) for g in split(f)],reverse=True)[:12])
    try:
        out,ans=solve(f,gains,c)
        print('log2 floor',out[0].bit_length()-1,'gain',out[1])
    except Limit as e:
        print('capped',e)
    print(len(c.nodes),dict(c.work),flush=True)
if __name__=='__main__':
    for a,b in ((0,2),(1,2),(2,3)):
        for whole in (False,True):
            run(sys.argv[1],a,b,whole)

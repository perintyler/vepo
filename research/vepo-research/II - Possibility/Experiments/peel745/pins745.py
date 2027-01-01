from peel745 import *
args=next(args for key,args in cases() if key=='greedy')
a=Reform(args)
line=next(line for line in (Path(__file__).parent/'scope.log').read_text().splitlines() if line.startswith("ok greedy "))
target=ast.literal_eval(line[line.rindex('('):])
print("target",len(str(target[0])),target[1]/target[0])
for i in sorted(a.channels)[:1]+sorted(a.channels)[len(a.channels)//2:len(a.channels)//2+1]:
    p=solve("greedy",args,True,{i},set())
    q=solve("greedy",args,True,set(),{i})
    if 'unknown' in (p,q):print("abstain",i)
    else:
        assert p and q and combine(p,q,False)==target
        print("equal",i,p[2:],q[2:])

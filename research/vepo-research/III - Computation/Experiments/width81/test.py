from pathlib import Path
import ast,subprocess,sys,itertools
from collections import Counter
here=Path(__file__).parent
cost=Counter()
def run(rows):
    out=[]
    for i in range(0,len(rows),190):
        batch=rows[i:i+190]
        assert cost['parses']+len(batch)<=3000
        payload=b''.join(f'{len(s)}\n'.encode()+s for s in batch)
        r=subprocess.run([sys.argv[1]],input=payload,capture_output=True,check=True)
        for s,t in zip(batch,r.stdout.decode().splitlines(),strict=True):
            starts,count,label=t.split('\t')
            cost.update(parses=1,messages=int(count),starts=len(starts.split()),input=len(s))
            assert cost['messages']<=2000000
            if label=='clean':out.append(None)
            else:
                line,col,msg=label.split(':',2)
                p=([0]+[j+1 for j,b in enumerate(s) if b==10])[int(line)-1]+int(col)-1
                out.append((p,msg,label))
    return out
def grid(tag,patterns,lengths):
    texts=[a+b'q'*k+b for a,b in patterns for k in lengths]
    result=iter(run(texts))
    winners=[]
    for i,(a,b) in enumerate(patterns):
        t=[next(result) for _ in lengths]
        for j,(x,y) in enumerate(itertools.pairwise(t)):
            if x and y and x[0]<len(a) and y[0]<len(a) and x[:2]!=y[:2]:
                winners.append((i,lengths[j],lengths[j+1],x,y))
                break
    print('search',tag,len(patterns),len(lengths),len(winners),winners[:3])
    for i,l,r,_,_ in winners[:4]:
        a,b=patterns[i]
        xs=[a+b'q'*k+b for k in range(l,r+1)]
        values=run(xs)
        for j,(x,y) in enumerate(itertools.pairwise(values)):
            if x and y and x[0]<len(a) and y[0]<len(a) and x[:2]!=y[:2]:
                print('witness',tag,i,(a,b),l+j,x,y)
                assert run([xs[j],xs[j+1],xs[j]])==[x,y,x]
                break
ctx=[(b'package\nc f(){t: ,',b']:}')]
for line in (here.parent/'reversal64/pairs.txt').read_text().splitlines():
    (a,b,k),_,_=ast.literal_eval(line)
    if (a,b) not in ctx:ctx.append((a,b))
grid('comment',[(a+b'/*\n\n\n',b' \n*/'+b) for a,b in ctx[:68]],[1,24,32,48,80,120,160])
grid('identifier',[(a+b' ',b' '+b) for a,b in ctx[:250]],[1,9,33,65,97,161])
grid('space',[(a+b'/*',b'*/'+b) for a,b in ctx[:32]],[1,40,80,120,160])
for a,b in [(b'package p\nfunc ',b'() {}\n'),(b'package p\n/*',b'*/\nvar z int\n')]:
    assert not any(run([a+b'q'*k+b for k in range(1,201,4)]))
print('totals',dict(cost))

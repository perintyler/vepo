import json,sys
from test_suite import compare,hard,random_cases,formula,answer
from suite import suite
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent/'cut01'))
from test_interval import real,mtbdd


def emit(case):
    y,row=compare(case)
    n=row['n']
    row['mt']=[mtbdd(y,o)[0] for o in (range(n),tuple(reversed(range(n))))]
    print(json.dumps(row),flush=True)


def source():
    blocks=[(i,a.splitlines(True),b.splitlines(True)) for i,(a,b) in enumerate(real())]
    scores=[(1,(i*3)%7-2) for i in range(12)]
    yield 'braces',blocks,[(408,b'}\n'),(482,b'}\n')],scores,8
    for name,mask,start in [('tail',4095,380),('mix',2902,380),('wide',4095,1)]:
        lines=[s for i,z,o in blocks for s in (o if mask>>i&1 else z)]
        yield name,blocks,list(enumerate(lines[start-1:],start)),scores,8


if __name__=='__main__':
    assert __debug__
    for case in random_cases():
        emit(case)
    for case in source():
        emit(case)
    emit(hard(6,4))
    emit(formula(8,[(i,i,-i) for i in range(1,9)]))
    emit(('fixed',[(i,'ab','ba') for i in range(12)],[(2*i+1,'b') for i in range(12)],[(0,1)]*12,8))
    emit(('redundant',[(i,'','a') for i in range(10)]+[(0,'a'*12,'a'*12)],[(11,'a')],[(1,1)]*10,8))
    n,k=48,32
    case=hard(n,k)
    dist,f,w=suite(*case[1:])
    assert dist['P']==1<<(n-1) and dist['U']==0
    assert f==[(i,i,(((1<<k)-1)<<n)+(1<<i)-1) for i in range(1,9)]
    assert answer(case[1],case[2],f[-1][-1])=='P'
    print(json.dumps(dict(name='scale',n=n+k,tests=k+1,dist=dist,f=f,work=w)))

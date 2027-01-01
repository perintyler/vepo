from test_pivot import oracle,outcome
from before import pivotal
import json,sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent/'rank02'))
from trial import real,real_case
from test_rank import generated,hidden
from rank import support


def trial(name,n,blocks,r,scale=False):
    row = dict(name=name,n=n,r=r)
    got,row['joint'] = pivotal(n,blocks,r)
    row['answer'] = got
    if not scale:
        expected = oracle(n,blocks,r)
        assert got == expected,(name,got,expected)
        bits,row['prior'] = support(n,blocks,r)
        assert bits == [i for i,(k,_) in enumerate(got) if k]
        slow,row['separate'] = pivotal(n,blocks,r,separate=True)
        assert slow==got
        untrimmed,row['untrimmed'] = pivotal(n,blocks,r,trim=False)
        assert untrimmed==got
    for i,(k,m) in enumerate(got):
        if k:
            assert (m>>i)&1==0
            assert outcome(blocks,r,m)!=outcome(blocks,r,m|(1<<i))
    if name=='hidden' and n>=3:
        assert all(k==1<<(n-2) for k,m in got)
    print(json.dumps(row),flush=True)


if __name__=='__main__':
    assert __debug__
    for name,blocks,r,scores,budget in generated():
        trial(name,len(scores),blocks,r)
    for n in (1,2,3,4,8,12):
        trial('hidden',n,hidden(n),n+1)
    for n,r in ((12,231),(6,231),(12,8),(12,999),(12,430)):
        trial('lookup',n,real_case(n,r)[1],r)
    for r in (408,482):
        def label(data):
            return ''.join('P' if w==b'}\n' else 'F' for w in data.splitlines(True))
        trial('brace',12,[(i,label(a),label(b)) for i,(a,b) in enumerate(real())],r)
    trial('xor',2,[(0,'','P'),(1,'PF','FP')],2)
    trial('missing',1,[(0,'','P')],1)
    for n in (16,24,32,64):
        try:
            trial('hidden',n,hidden(n),n+1,True)
        except OverflowError as e:
            print(json.dumps(dict(name='cap',n=n,why=str(e))))
            break

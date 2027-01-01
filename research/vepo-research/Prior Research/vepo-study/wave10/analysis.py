from pins import *
from collections import Counter
from itertools import product
import difflib
sys.path.insert(0,str(root/'wave9/final'))
from planner import plan
def sizes(items):
    return {p:dict(size=len(b),sha=sha(b),executable=p.startswith('scripts/'))for p,b in items.items()}
def changes(items):
    total=0
    for p,b in items.items():
        diff=list(difflib.diff_bytes(difflib.unified_diff,original[p].splitlines(),b.splitlines()))
        total+=sum(s.startswith((b'+',b'-'))for s in diff[2:])
    return total

def verify():
    for f in ('protocol.sha','held.sha'):
        for line in (base/f).read_text().splitlines():
            digest,path=line.split()
            assert sha((base/path).read_bytes())==digest
    receipts=read('receipts')
    for label,r in receipts.items():
        inputs={} if label=='base'else {p:b for c in label for p,b in submitted(c).items()}
        assert sizes({**original,**inputs})==r['files']
    for a,label in zip('abcd','XYNM'):
        assert submitted(a)==files(base/'review'/label)
    assert read('standalone')['before']['files']==sizes(original)
    assert read('standalone')['files']==read('product')['files']==sizes(files(base/'final'))
    assert read('standalone')['pin']==(root/'selector.id').read_text().strip()
    assert read('product')['pin']==(root/'rawpaths.id').read_text().strip()
    totals=[0,0,0]
    for rows in zip(*[read(n)for n in ('count0','countchecked','countunion')],strict=True):
        for i,r in enumerate(rows):
            assert r['deltas']==[receipts[r['tag']]['pin']] and r['statuses']==['clean']
            assert all(r[k]==rows[0][k]for k in ['sha','paths','tag'])
            assert set(map(tuple,r['calls']))==set(map(tuple,rows[0]['calls']))
            assert r['n']==len(r['calls'])
            totals[i]+=r['n']
    return totals

def score():
    counts=verify()
    held={k:dict(Counter(x['status']for x in read('held-'+k)))for k in ['base','a','b','final']}
    echo=read('echo')
    runs=read('runs')
    assert all(runs['base'+t]['code']==101 and all(runs[i+t]['code']==0 for i in 'ab')for t in 'cd')
    final=read('finaltests')
    assert final['finalfinal']['code']==0 and final['basefinal']['code']==101 and final['finalfmt']['code']==0
    usage=read('usage')
    cost={}
    for k in 'abcd':
        u=usage['v10'+k]['usage']
        cost[k]=u['total_tokens']-u['cached_input_tokens']
    # Independent static verdicts in implementations.md and tests.md.
    accepted={k:echo[k]['ok']and not held[k].get('fail') for k in 'ab'}
    accepted.update(c=True,d=False)
    signals=[((i,),cost[k],0) for i,k in enumerate('abcd')]
    for group in ('ab','cd'):
        signals.append((tuple('abcd'.index(k)for k in group if accepted[k]),0,1))
    # Unit credit is separable. A complete green delivery also requires a viable pair.
    frontier=plan(4,signals,[],sum(cost.values()))
    alternatives={}
    for m in range(16):
        selected=''.join(c for i,c in enumerate('abcd') if m>>i&1)
        tokens=sum(cost[c] for c in selected)
        reward=sum(any(k in selected and accepted[k] for k in role)for role in ('ab','cd'))
        alternatives[selected]=[tokens,reward,m]
    oracle=[]
    for c,v,m in sorted(alternatives.values(),key=lambda r:(r[0],-r[1],r[2])):
        if not oracle or oracle[-1][1]<v:oracle.append((c,v,m))
    assert tuple(oracle)==frontier
    assert held['final'].get('fail',0)==0 and echo['final']['ok']
    return dict(accepted=accepted,reads=counts,held=held,frontier=frontier,groups=alternatives,
                changes={k:changes(submitted(k))for k in 'abcd'},final_lines=changes(files(base/'final')))
if __name__=='__main__':
    r=score();print(r);save('results',r)

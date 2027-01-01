from all837 import solve,unsupported,Budget
from factored_spectrum import FactoredSpectrum
from pack835 import full
from pathlib import Path
import json,gc
E=Path(__file__).parent

def cases():
    for l in (E/'data.log').read_text().splitlines():
        r=json.loads(l)
        args=list(map(tuple,r['B'])),list(map(tuple,r['F'])),{int(i):tuple(q) for i,q in r['D'].items()},[(p,tuple(q),v) for p,q,v in r['K']]
        for j,input in enumerate(r['inputs']):
            x={i:i in input for i in r['V']}
            yield r['key'],j,(x,*args)

def trial(args,out):
    z=FactoredSpectrum(*args,delay=2)
    b=[v for p,t,v in args[-1]]
    scale=sum(b)+1
    out.update(counts=z.counts,compile=z.work,arithmetic=z.arithmetic)
    if not z.counts:return
    answers={}
    for tag,weights in [('k',[scale+v for v in b]),('b',[v*(len(b)+1)+1 for v in b]),('max',[-1]*len(b))]:
        w=out[tag]=Budget()
        answers[tag]=full(z,w,weights)
    out['outer']={d:[*divmod(answers['k'][d][0],scale),*divmod(answers['b'][d][0],len(b)+1),-answers['max'][d][0]] for d in z.counts}
    w=out['work']=Budget()
    result=solve(z,b,w)
    assert result.keys()==z.counts.keys()
    for d,rows in result.items():
        k,c,n=rows[0];l,f,m=rows[-1]
        assert (scale*k+c,n)==answers['k'][d]
        assert (f*(len(b)+1)+l,m)==answers['b'][d]
        assert sum(x[2] for x in rows)<=z.counts[d]
    out.update(front=result,miss={d:unsupported(row) for d,row in result.items() if unsupported(row)})

if __name__=='__main__':
    prior=list(map(json.loads,(E.parent/'earlier836/main.log').read_text().splitlines()))
    for key,j,args in cases():
        gc.collect()
        t=next(r for r in prior if r['key']==key)['results'][j]
        out=dict(key=key,j=j)
        try:
            trial(args,out)
            assert out['counts'][t['d']]==t['population']
            assert [list(r) for r in out['front'][t['d']]]==t['front']
        except OverflowError as exc:out['unknown']=str(exc)
        print(json.dumps(out,sort_keys=True),flush=True)

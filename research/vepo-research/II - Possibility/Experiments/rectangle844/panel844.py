from ablate838 import *
from rect844 import build,FactoredProof,Edge
from choose841 import forecast
from donors837 import full,solve,unsupported,Budget
E=Path(__file__).parent
def run(args,out):
    z=build(args,out['mode'],FactoredProof)
    w=out['plan']=Budget()
    out.update(compile=z.work,arithmetic=z.arithmetic)
    out['score']=forecast(z,w)
    if out['mode']=='orig':return
    z.counts=z.circuit.finish(Edge(z.root.gate,z.root.shift,0))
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
    for key,j,args in cases():
        if key!=143:continue
        for tag,data in inputs(args):
            if tag not in ['both','provider']:continue
            for mode in ['orig','row','column','best']:
                gc.collect()
                out=dict(key=key,j=j,tag=tag,mode=mode)
                try:run(data,out)
                except OverflowError as exc:out['unknown']=str(exc)
                print(json.dumps(out,sort_keys=True),flush=True)

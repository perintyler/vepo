from ablate838 import cases,inputs,json,gc,Path
from choose841 import build,forecast,Budget
E=Path(__file__).parent
if __name__=='__main__':
    for key,j,args in cases():
        if key!=143:continue
        for kind,data in inputs(args):
            if kind!='provider':continue
            for tag in ['fill0','fill2','degree0']:
                gc.collect()
                w=Budget()
                out=dict(j=j,tag=tag,plan=w)
                try:
                    z=build(data,tag)
                    out.update(work=z.work,proof=z.arithmetic)
                    out['score']=forecast(z,w)
                    del z
                except OverflowError as err:out['unknown']=str(err)
                print(json.dumps(out,sort_keys=True),flush=True)

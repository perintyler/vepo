from donors837 import cases,trial,gc,json,Path
E=Path(__file__).parent

def inputs(args):
    x,B,F,D,K=args
    for tag,hard,c in [('both',F,D),('caller',B,D),('provider',F,{}),('base',B,{})]:
        yield tag,(x,B,hard,c,K)
    for tag,b in [('reverse',[v for p,t,v in reversed(K)]),('constant',[1]*len(K))]:
        yield tag,(x,B,F,D,[(p,t,u) for (p,t,v),u in zip(K,b,strict=True)])

if __name__=='__main__':
    for key,j,args in cases():
        for tag,data in inputs(args):
            gc.collect()
            out=dict(key=key,j=j,tag=tag)
            try:trial(data,out)
            except OverflowError as e:out['unknown']=str(e)
            print(json.dumps(out,sort_keys=True),flush=True)

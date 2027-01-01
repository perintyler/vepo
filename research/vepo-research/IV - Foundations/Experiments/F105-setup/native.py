from triple_setup import run,syntax
paths=tuple("research/foundations/"+s+".py" for s in
            ("audit","visibility","planner","information","offsets","capacity","receipts","policy","portfolio","sampling"))
ids=("67e1ed143863523e7f50a711648ba4cec0343f3015b60478de19343a8c35072f","39a073cc1872d72525d1ff884ec1fb8550fb14a45f20d01e1c38cc6b83381a2a")
calls=0
def check(delta,batch):
    global calls
    calls+=1
    assert calls<=6
    return syntax(delta,batch)
for mode in ("off","excluded","included"):
    public,delta,result=run(paths,lambda s: ids[int(s.included)],inspect=check,
         error=int(mode!="off"),draw=lambda limit: int(mode=="included")*(limit-1))
    assert not result.faults and not result.unchecked
    assert len(result.batches)==1+(mode!="off")
    assert (paths[0] in result.batches[0])==public.included
    print(mode,delta,tuple(map(len,result.batches)),len(public.touched(result.batches[0])))
print('calls',calls)

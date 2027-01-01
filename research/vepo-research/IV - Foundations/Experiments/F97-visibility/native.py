from visibility import execute, schedule, syntax
ids={"base":"4f65fc42da56f52d057c12b96bdc0e4122d29f4585b4cd6cc451685af65f02de", "head":"b364fe6a7e67d5bce4a3d3a4e7584c61e454582a901feea7952ce95005b8b509"}
order=schedule(ids,{("head","base"):2,("base","head"):5},waves=2)
paths=tuple("research/foundations/"+s+".py" for s in ("audit","information","portfolio","planner"))
calls=0
def bind(site,prior):
    assert list(prior)==([] if site=="base" else ["base"])
    return ids[site]
def check(delta,batch):
    global calls
    calls+=1
    assert calls<=6
    labels=syntax(delta,batch)
    print(delta,batch,labels)
    return labels
for error in (0,1):
    results=execute(order,paths,bind,check,error=error,draw=lambda limit:0)
    for site,(delta,r) in results.items():
        assert ids[site]==delta and not r.faults and not r.unchecked
        assert len(r.batches)==1+error
print("native",calls)

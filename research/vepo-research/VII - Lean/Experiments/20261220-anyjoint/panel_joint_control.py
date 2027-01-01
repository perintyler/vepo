"""Exhaust small availability schedules on a two-bit observation panel."""
from itertools import product


def run(where,build=False):
    rows=[]
    for a,b in product((0,1),repeat=2):
        for schedule in product(("ready","error","waiting"),repeat=4):
            bits=(a,b,a,b)
            reply=tuple(bit if s=="ready" else s for bit,s in zip(bits,schedule))
            ready=all("ready" in schedule[i::2] for i in range(2))
            rows.append(((schedule,(a,b)),reply,ready))
    checked=masked=0
    for (k,r,d),(j,t,_) in product(rows,repeat=2):
        assert k!=j or r==t
        if d:
            assert (k==j)==(r==t)
            checked+=1
        if k!=j and r==t:
            masked+=1
    assert masked>0
    # Cold store, acquisition error, equivalent hit and replacement.
    resident=None
    for i,hit in [(4,False),(None,False),(4,True),(115,False),(115,True)]:
        if i is None:
            assert not hit
            continue
        code,response,_=rows[i]
        if hit:
            assert resident==(code,response)
        resident=code,response
    print(checked,"ready comparisons,",masked,"masked disagreements, cold hit/error replay")

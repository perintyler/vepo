"""Layered optimization of arbitrary position-evidence menus."""
from bisect import bisect_right, bisect_left
from pins import changes,check


def minimum(text, edits, menus, exact=False):
    """One menu per edit, each option is (cost, sorted permitted starts)."""
    check(text,edits)
    if len(edits)!=len(menus):
        raise ValueError
    if not edits:
        return 0,()
    bounds=[]
    for e,menu in zip(edits,menus):
        entry=[]
        valid=set(e.starts)
        for cost,starts in menu:
            if (cost<0 or e.intended not in starts or not set(starts)<=valid or
                tuple(starts)!=tuple(sorted(set(starts)))):
                raise ValueError
            bad=[x for x in starts if x!=e.intended and (exact or changes(text,e,x))]
            entry.append((max((x for x in bad if x<e.intended),default=-1),
                          min((x for x in bad if x>e.intended),default=len(text)+1)))
        bounds.append(entry)
    if exact:
        result=[]
        for i,(e,menu) in enumerate(zip(edits,menus)):
            end=edits[i-1].intended+len(edits[i-1].old) if i else -1
            stop=edits[i+1].intended if i+1<len(edits) else len(text)+1
            values=[(option[0],j) for j,option in enumerate(menu)
                    if bounds[i][j][0]<=end and bounds[i][j][1]+len(e.old)>=stop]
            if not values:
                return None
            result.append(min(values))
        return sum(v for v,j in result),tuple(j for v,j in result)

    latest=[[p for p in e.starts if p>=e.intended] for e in edits]+[[len(text)+1]]
    layer={(-1,s):0 for s in latest[0]}
    pred=[]
    for i,(e,menu) in enumerate(zip(edits,menus)):
        new={}
        back={}
        for prev in {p for p,l in layer}:
            for j,(cost,starts) in enumerate(menu):
                lower,upper=bounds[i][j]
                if lower>prev:
                    continue
                end=starts[bisect_right(starts,prev)]+len(e.old)
                for stop in latest[i+1]:
                    if upper+len(e.old)<stop:
                        break
                    last=starts[bisect_left(starts,stop-len(e.old))-1]
                    prior=(prev,last)
                    if prior not in layer:
                        continue
                    candidate=layer[prior]+cost
                    key=(end,stop)
                    if key not in new or candidate<new[key]:
                        new[key]=candidate
                        back[key]=(prior,j)
        if not new:
            return None
        layer=new
        pred.append(back)
    vertex=min(layer,key=layer.get)
    result=layer[vertex]
    chosen=[]
    for back in reversed(pred):
        vertex,j=back[vertex]
        chosen.append(j)
    return result,tuple(reversed(chosen))

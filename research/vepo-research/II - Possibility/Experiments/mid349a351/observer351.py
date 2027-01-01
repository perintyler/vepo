from collections import defaultdict,Counter
from attachment_check import modules,records
from line_edits import _HEAD,_USE,_lines
from visit_route import targets
def info(state,names,w):
    decl=defaultdict(list);uses=set();prefix=set();unbound=0
    table=modules(state)
    for p,buf in state.items():
        w.charge("bytes",len(buf))
        for line in _lines(buf):
            heads={m.start(1)for m in _HEAD.finditer(line)}
            for m in _USE.finditer(line):
                w.charge('sites',1)
                if m.start(1)in heads:decl[m[1]].append((p,line))
                else:uses.add((m[1],p,line))
        for choice in targets(p,buf):
            unbound+=sum(bool(state.get(q))for q in choice)!=1
        if p in table.values():
            prefix.update(records(p,buf,names))
    return decl,uses,prefix,table,unbound

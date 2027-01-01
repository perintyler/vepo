"""Compile a finite job DAG into verified subgraphs of optimal routes."""
import argparse
import json
from itertools import combinations
from pathlib import Path

from deadlines import compile_caps
from enrich import compatible, extend
from modes import packing, partition, prepare, safe
from pathtrace import plan
from progress import _bits
from remap import compile_routes
from splicing import factor
from synclabel import synthesize


def need(ok, message):
    if not ok:
        raise ValueError(message)


def parse(spec):
    ids = {}

    def mask(names):
        need(type(names) is list and all(type(x) is str for x in names), "file list")
        need(len(set(names)) == len(names), "duplicate file")
        return sum(1 << ids.setdefault(x,len(ids)) for x in names)

    ps, m, w = [], {}, {}
    need(type(spec) is dict and set(spec)=={"jobs","target"}, "workflow")
    need(type(spec["jobs"]) is list, "jobs")
    for j,row in enumerate(spec["jobs"]):
        need(type(row) is list, "parents")
        ps.append([])
        for entry in row:
            need(type(entry) is list and len(entry)==3, "job")
            i, cost, files = entry
            need(type(i) is int and -1<=i<j and (i,j) not in m, "parent")
            need(type(cost) is int and cost>=0, "duration")
            ps[j].append(i)
            m[i,j], w[i,j] = mask(files), cost
    return ps,m,w,mask(spec["target"])


def language(data, caps):
    """Independently certify costs and decode to original edge identities."""
    ps,m,w,t = data
    need(caps and all(type(x) is int and x>=0 for p in caps for x in p), "cost list")
    need(all(a<c and b>d for (a,b),(c,d) in zip(caps,caps[1:])), "cost order")
    model = compile_routes(ps,m,w,t,m)
    upper = sum(w.values())
    gaps = [(caps[0][0]-1,upper),(upper,caps[-1][1]-1)]
    gaps += [(u-1,h-1) for (_,h),(u,_) in zip(caps,caps[1:])]
    nodes,roots,_ = compile_caps(model.parents,model.masks,model.weights,caps+gaps)
    n = len(caps)
    need(not any(roots[n:]) and all(roots[:n]), "incomplete frontier")
    # Each nonempty root has exactly the terminal arc. Decode only below it.
    index = {-1:-1, **dict(enumerate(model.node))}
    decoded = []
    for count,row in nodes:
        decoded.append((count,tuple(((index[i],index[j]),k)
                                    for (i,j),k in row if j in index)))
    heads = []
    for r in roots[:n]:
        need(len(nodes[r][1])==1, "terminal")
        heads.append(nodes[r][1][0][1])
    family = prepare(factor(decoded,heads))
    counts = [nodes[r][0] for r in roots[:n]]
    need(family.nodes[family.root][0]==sum(counts), "ambiguous lift")
    return family,decoded,heads,counts


def edge_set(path, sink):
    need(type(path) is list and all(type(v) is int for v in path), "route")
    need((path[-1] if path else -1)==sink and
         all(a<b for a,b in zip([-1]+path,path)), "endpoint")
    return set(zip([-1]+path,path))


def covered(f, groups, limit=100000):
    allowed = dict.fromkeys(f.allowed,0)
    for i,g in enumerate(groups):
        for e in g:
            allowed[e] |= 1 << i
    seen = set()
    todo = [(f.root,(1<<len(groups))-1)]
    while todo:
        k,active = todo.pop()
        if not active:
            return False  # Every state is on an accepting run.
        if (k,active) in seen:
            continue
        seen.add((k,active))
        if len(seen)>limit:
            raise OverflowError("cover product")
        for e,c in f.nodes[k][1]:
            todo.append((c,active & allowed[e]))
    return True


def validate(f, groups, witnesses):
    need(groups and all(safe(f,g) for g in groups), "unsafe subgraph")
    need(covered(f,groups), "missing route")
    need(witnesses and all(safe(f,g) for g in witnesses), "invalid witness")
    need(all(not safe(f,a|b) for a,b in combinations(witnesses,2)), "compatible witnesses")
    return {"lower":len(witnesses),"upper":len(groups),"optimal":len(witnesses)==len(groups),
            "routes":f.nodes[f.root][0]}


def check(spec, result):
    need(type(result) is dict and set(result)=={"frontier","modes","packing"}, "output fields")
    need(all(type(result[x]) is list for x in result), "expected arrays")
    rows = result["frontier"]
    need(all(type(p) is list and len(p)==3 and type(p[2]) is int for p in rows), "frontier")
    f,_,_,counts = language(parse(spec),[(a,b) for a,b,_ in rows])
    need(counts==[p[2] for p in rows], "route counts")
    groups = []
    for row in result["modes"]:
        need(type(row) is list and all(type(e) is list and len(e)==2 and
             all(type(i) is int for i in e) for e in row), "mode")
        groups.append(set(map(tuple,row)))
    return validate(f,groups,[edge_set(p,f.sink) for p in result["packing"]])


def optimize(spec):
    data = parse(spec)
    ps,m,w,t = data
    labels = extend(*compatible(ps,m),synthesize(ps,m)[0])
    rows,_ = plan(ps,m,w,t,labels)
    need(rows, "no feasible route")
    caps = [(a,b) for a,b,_ in rows]
    f,nodes,heads,counts = language(data,caps)
    bundles,examples = [],[]
    for head in heads:
        part = factor(nodes,[head])
        paths = [part.select([min(k,n-1) for n in part.sizes]) for k in range(3)]
        examples.extend(map(list,paths))
        group = prepare(part).allowed
        if safe(f,group):
            bundles.append(group)
        else:
            if part.nodes[part.root][0]+len(bundles)>16:
                raise OverflowError("non-closed family")
            from itertools import product
            bundles.extend(edge_set(list(part.select(p)),f.sink)
                           for p in product(*map(range,part.sizes)))
    split,_,_ = partition(f,bundles)
    need(split is not None, "no partition")
    groups = [set().union(*(bundles[i] for i in _bits(s))) for s in split]
    candidates = [edge_set(p,f.sink) for p in examples]
    ids,_ = packing(f,candidates)
    validate(f,groups,[candidates[i] for i in ids])
    return {"frontier":[[a,b,n] for (a,b),n in zip(caps,counts)],
            "modes":[list(map(list,sorted(g))) for g in groups],
            "packing":[examples[i] for i in ids]}


def select(spec, result, mode, rank):
    """Check a program, then unrank in increasing next-vertex order."""
    check(spec,result)
    need(0<=mode<len(result["modes"]), "mode index")
    ps,m,w,t = parse(spec)
    sink = len(ps)-1
    out = {i:[] for i in range(-1,len(ps))}
    for i,j in sorted(set(map(tuple,result["modes"][mode]))):
        out[i].append(j)
    size = {sink:1}
    for v in reversed(range(-1,sink)):
        size[v] = sum(size[j] for j in out[v])
    need(0<=rank<size[-1], "rank")
    i = -1
    path = []
    work = height = support = 0
    times = {}
    while i!=sink:
        for j in out[i]:
            if rank < size[j]:
                break
            rank -= size[j]
        else:
            raise ValueError("broken path count")
        e = i,j
        end = max((times.get(f,0) for f in _bits(m[e])),default=0)+w[e]
        for f in _bits(m[e]):
            times[f] = end
        work += w[e]
        height = max(height,end)
        support |= m[e]
        path.append(j)
        i = j
    need(support==t and any([work,height]==p[:2] for p in result["frontier"]), "replay")
    return {"route":path,"work":work,"span":height,"mode_size":size[-1]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workflow", type=Path)
    parser.add_argument("--check", type=Path)
    parser.add_argument("--select", type=int, nargs=2, metavar=("MODE","RANK"))
    args = parser.parse_args()
    if args.select is not None and args.check is None:
        parser.error("--select requires --check")
    try:
        spec = json.loads(args.workflow.read_text())
        if args.check is None:
            answer = optimize(spec)
        else:
            program = json.loads(args.check.read_text())
            answer = check(spec,program) if args.select is None else select(spec,program,*args.select)
        print(json.dumps(answer,sort_keys=True,separators=(',',':')))
    except (ValueError,OverflowError,RecursionError) as exc:
        parser.error(str(exc))

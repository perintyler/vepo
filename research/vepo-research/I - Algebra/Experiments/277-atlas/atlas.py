"""Three-objective route optimizer and independent cap checker for workflow JSON."""
import argparse
import json
from collections import Counter
from pathlib import Path

from charges import prune
from crosscost import score
from deadlines import compile_caps
from offsets import curve
from portfolio import need,parse
from progress import _bits
from remap import compile_routes
from splicing import factor
from tieboxes import boxes,holes,le
from triples import triples


def product_graph(spec):
    ps,m,w,t = parse(spec)
    graph = compile_routes(ps,m,w,t,m,limit=10000)
    end = len(graph.node)
    if not graph.parents[end]:
        return None
    live = {end}
    for v in range(end,-1,-1):
        if v in live:
            live.update(graph.parents[v])
    ids = {v:i-1 for i,v in enumerate(sorted(live))}
    names = {ids[v]:v if v==-1 else graph.node[v] for v in live if v!=end}
    rows = [[] for _ in range(ids[end]+1)]
    masks,work = {},{}
    for v in sorted(live-{-1}):
        for u in graph.parents[v]:
            a,b = ids[u],ids[v]
            rows[b].append(a)
            masks[a,b] = 0 if v==end else graph.masks[u,v]
            work[a,b] = graph.weights[u,v]
    return rows,masks,work,names


def discover(ps,m,w):
    pairs,_ = curve(ps,m,w)
    nodes,roots,_ = compile_caps(ps,m,w,pairs)
    seeds = []
    for root in roots:
        need(root>0,"unrealized seed")
        path = []
        while root>1:
            (_,v),root = nodes[root][1][0]
            path.append(v)
        seeds.append(tuple(reversed(path)))
    seeds.append(prune(m)[1][1][1:])
    rows,_ = triples(ps,m,w,incumbents=seeds)
    return [r[:3] for r in rows]


def check_frontier(ps,m,w,points):
    need(points and points==sorted(set(points)) and
         all(i==j or not le(x,y) for i,x in enumerate(points) for j,y in enumerate(points)),
         "expected a sorted antichain")
    top = sum(w.values())
    cap = top,top,score(Counter(f for mask in m.values() for f in _bits(mask)))
    need(all(le(x,cap) for x in points),"cost out of range")
    gaps = holes(points,cap)
    nodes,roots,_ = boxes(ps,m,w,points+gaps)
    need(all(roots[:len(points)]) and not any(roots[len(points):]),"frontier incomplete or infeasible")
    return [factor(nodes,[r]) for r in roots[:len(points)]]


def build(spec,claim=None):
    """Return the canonical report and a zero-based independent choice selector."""
    graph = product_graph(spec)
    rows,parts = [],[]
    if graph is not None:
        ps,m,w,names = graph
        if claim is None:
            points = discover(ps,m,w)
        else:
            need(type(claim) is list,"expected array")
            points = []
            for r in claim:
                need(type(r) is dict and type(r.get("cost")) is list and len(r["cost"])==3
                     and all(type(x) is int and x>=0 for x in r["cost"]),"invalid triple")
                points.append(tuple(r["cost"]))
        parts = check_frontier(ps,m,w,points)
        for point,f in zip(points,parts):
            choices = [[names[a],names[b],n] for a,b,n in zip(f.cuts,f.cuts[1:],f.sizes)
                       if n>1]
            rows.append(dict(cost=list(point),routes=f.nodes[f.root][0],choices=choices))
    if claim is not None:
        need(json.dumps(claim,sort_keys=True)==json.dumps(rows,sort_keys=True),"report mismatch")

    def select(index,ranks):
        need(type(index) is int and 0<=index<len(parts),"point index")
        f = parts[index]
        choices = rows[index]["choices"]
        need(len(ranks)==len(choices) and all(type(r) is int and 0<=r<n
             for r,(_,_,n) in zip(ranks,choices)),"supply one rank per variable interval")
        it = iter(ranks)
        word = f.select([next(it) if n>1 else 0 for n in f.sizes])
        return [names[v] for v in word[:-1]]
    return rows,select


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workflow",type=Path)
    parser.add_argument("--check",type=Path,help="verify a saved report without discovery")
    parser.add_argument("--choose",type=int,nargs='+',help="point index followed by interval ranks")
    args = parser.parse_args()
    try:
        claim = None
        if args.check:
            claim = json.loads(args.check.read_text())
            need(type(claim) is list,"expected report array")
        rows,select = build(json.loads(args.workflow.read_text()),claim)
        result = rows if args.choose is None else select(args.choose[0],args.choose[1:])
        print(json.dumps(result,separators=(',',':')))
    except (OSError,ValueError,OverflowError,RecursionError) as error:
        parser.error(str(error))


if __name__=="__main__":
    main()

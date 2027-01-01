from buffer881 import *
from attached_rules import TRUE
from source_space import Existential
from attachment_check import ROOT,SOURCE
from visit_route import targets
from ordinal_rules import parity_nullity,collide
from preference_cores import simplify_units
from collections import defaultdict,Counter
from functools import cache
from graphlib import TopologicalSorter
from hashlib import sha256
E=Path(__file__).parent

def required(r,guards,F,w):
    if TRUE in guards:return 'fixed'
    if any(-t in guards for t in guards):return 'either'
    if simplify_units([(r,),*((-t,) for t in guards),*F],w) is None:return 'refuted'
    return 'unknown'

def test():
    w=Budget()
    assert collide([(1,b'x\n'),(2,b'x\n')],w)
    assert collide([(1,b'x\n'),(0,b'y\n'),(2,b'x\n')],w) is None
    assert required(1,[2],[],w)=='unknown'
    assert required(1,[2],[(-1,3),(-3,2)],w)=='refuted'
    assert required(1,[],[(-1,)],w)=='refuted'
    assert list(targets('crates/a/src/lib.rs',b'mod b;\n'))
    assert not list(targets('crates/a/src/lib.rs',b'//mod b;\n'))

def certify(a,z):
    w=Budget()
    counts=Counter()
    atlas=a.atlas
    streams=dict(zip(atlas.paths,atlas.streams,strict=True))
    assert len(streams)==len(atlas.paths)
    F={tuple(c) for c in z['F']}
    w.charge('hard',sum(map(len,F)),2000000)
    assert set(a.clauses)<=F
    assert a.source|a.gates.keys()==set(z['V'])
    assert a.source.isdisjoint(a.gates)
    known=streams.keys()
    paths=[p for p in atlas.paths if SOURCE.fullmatch(p)]
    parents=defaultdict(lambda:defaultdict(set))
    graph=TopologicalSorter()
    guards=defaultdict(list)
    chunks=[]
    for p in paths:
        graph.add(p)
        stream=streams[p]
        if any(g for g,b in stream):
            counts['variable']+=1
            assert all(b.endswith(b'\n') for g,b in stream)
            if parity_nullity(stream,w):
                counts['product']+=1
                assert collide(stream,w) is None
            else:counts['parity']+=1
        for j,(g,b) in enumerate(stream):
            if not b:
                assert not g
                continue
            w.charge('input',len(b))
            s=(1 if g>0 else -1)*atlas.rep[abs(g)] if g else TRUE
            guards[p].append(s)
            chunks.append((p,j,s,len(b)))
            for names in targets(p,b):
                q,=known.intersection(names)
                assert SOURCE.fullmatch(q) and not ROOT.fullmatch(q)
                parents[q][p].add(s)
                graph.add(q,p)
                counts['arcs']+=1
    gates={tuple(row):i for i,row in a.gates.items()}
    assert len(gates)==len(a.gates)
    for i,row in a.gates.items():
        assert tuple(sorted((-i,*row))) in F and all(tuple(sorted((i,-t))) in F for t in row)
    def either(values):
        values=set(values)-{-TRUE}
        if not values:return -TRUE
        if TRUE in values or any(-t in values for t in values):return TRUE
        if len(values)==1:return next(iter(values))
        return gates[tuple(sorted(values))]
    reach={}
    unknown=[]
    for p in graph.static_order():
        if ROOT.fullmatch(p):r=TRUE
        else:
            assert parents[p]
            r=either(-either([-reach[parent],-either(guards_here)]) for parent,guards_here in parents[p].items())
            code=required(r,guards[p],F,w)
            counts[code]+=1
            if code=='unknown':unknown.append((p,r,guards[p]))
        reach[p]=r
    terms=[[p,[reach[p],g],n] for p,j,g,n in chunks]
    assert terms==z['K']
    counts.update(paths=len(paths),gates=len(gates),chunks=len(chunks))
    return dict(counts=counts,unknown=unknown,work=w)

def main(folders):
    test()
    prior={z['key']:z for z in map(json.loads,(E.parent/'buffer881/data.log').read_text().splitlines())}
    native={z['key']:z for z in map(json.loads,(E.parent/'native894/sweep.log').read_text().splitlines())}
    for key,end,refs,src in sources(folders):
        gc.collect()
        z=prior[key]
        assert z['refs']==refs
        w=Budget()
        w.charge('live',1)
        a=Existential(*src,w)
        w.charge('live',128)
        r=certify(a,z)
        w.charge('live',128)
        print(json.dumps(dict(r,key=key,refs=refs,construction=w,volume=native[key]['volume']),sort_keys=True),flush=True)
        del a
if __name__=='__main__':main(list(map(Path,sys.argv[1:])))

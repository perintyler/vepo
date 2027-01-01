from collections import Counter
from dataclasses import replace
from math import prod
import random

from git_line_order import load, packets, lines, serial
from line_order import File, START, END
from producers import Problem, effects, propagate, Refused, closure


def rename(h,idmap):
    return replace(h,span=tuple((idmap[j],i) if j>=0 else (j,i) for j,i in h.span))


def collect(regular, context, idmap, rng):
    actual, arcs, model = {}, set(), Problem()
    data = {}
    for name, versions in sorted(regular.items()):
        start,raw=versions[0]
        stream=packets(versions,context,arcs,Counter())
        jobs=list(stream)
        rng.shuffle(jobs)
        scrambled={idmap[j]:[rename(h,idmap) for h in stream[j]] for j in jobs}
        creator=idmap[start]
        data[name]=(creator, lines(raw),scrambled,versions[-1][1])
        model.add(name,creator,len(lines(raw)),scrambled)
        # Hold out read attribution from the inference routines.
        f=File(creator,lines(raw))
        for j in stream:
            job=idmap[j]
            group=scrambled[job]
            for pair in effects(job,group)[0]:
                if (name,pair) in model.sites:
                    actual[(name,pair),job]=f._links[pair].writer
            f.apply(job,group)
    assert len(actual)==model.stats['uncertain']
    truth={(idmap[i],idmap[j]) for i,j in arcs}
    assert closure(model.jobs,model.certificate(actual))==closure(model.jobs,truth)
    return model,actual,data


def replay(model, data, solution):
    edges=model.certificate(solution)
    successors=closure(model.jobs,edges)
    # Descendant count is strictly decreasing along a DAG edge.
    order=sorted(model.jobs,key=lambda j:(-len(successors[j]),j))
    rank={j:i for i,j in enumerate(order)}
    assert all(rank[a]<rank[b] for a,b in edges)
    for name,(creator,payload,jobs,final) in data.items():
        f=File(creator,payload)
        for job in sorted(jobs,key=rank.get):
            for pair in effects(job,jobs[job])[0]:
                site=name,pair
                if site in model.sites:
                    assert f._links[pair].writer==solution[site,job]
            f.apply(job,jobs[job])
        assert f.read()==final


def solve(model, actual, data, augmented):
    rootcost,search=Counter(), Counter()
    certain,openings,_=propagate(model,{},rootcost)
    assert all(actual[k]==v for k,v in certain.items())
    assert all(actual[k] in vals for k,vals in openings.items())
    print('augmented',augmented,'root',dict(rootcost),'forced',len(certain),
          'unknown',len(openings),'product_bits',prod(map(len,openings.values())).bit_length(),
          'distribution',dict(Counter(map(len,openings.values()))),flush=True)
    stack=[(certain,openings)]
    solutions=0
    first=None
    matched=False
    while stack and search['states']<4096 and search['candidate_checks']<2_000_000:
        fixed,domains=stack.pop()
        search['states']+=1
        if domains is None:
            try:
                fixed,domains,_=propagate(model,fixed,search)
            except Refused:
                search['rejected']+=1
                continue
        if not domains:
            model.certificate(fixed)
            solutions+=1
            matched|=(fixed==actual)
            if first is None:
                first=fixed
        else:
            k=min(domains,key=lambda x:(len(domains[x]),x))
            for w in reversed(domains[k]):
                stack.append((fixed|{k:w},None))
    assert stack or matched
    print('solutions',solutions,'matched',matched,'unexplored nodes',len(stack),
          dict(search),flush=True)
    if first is not None:
        replay(model,data,first)
        print('verified one blind schedule, different assignments',
              sum(actual[k]!=v for k,v in first.items()),flush=True)


def main():
    ids, paths, regular, opaque, scan = load()
    print('source',len(ids),len(regular),len(opaque),dict(scan),flush=True)
    idmap=list(range(len(ids)))
    rng=random.Random(1219)
    rng.shuffle(idmap)
    for radius in (1,3):
        model,actual,data=collect(regular,radius,idmap,rng)
        print('context',radius,dict(model.stats),len(model.edges),'edges',flush=True)
        solve(model,actual,data,False)
        model.jobs.update(idmap)
        model.edges.update((idmap[a],idmap[b]) for a,b in serial(opaque))
        solve(model,actual,data,True)
        del model,data

if __name__=='__main__':
    main()

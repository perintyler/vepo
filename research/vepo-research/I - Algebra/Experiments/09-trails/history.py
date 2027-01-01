"""Bounded whole-commit order search on the first-parent Git lineage."""
from collections import Counter, defaultdict
from itertools import islice, product
from math import prod
from pathlib import Path
import sys
sys.path.insert(0, str(Path('research/delta-algebra').resolve()))
from git_replay import git, TIP, changes, fold
from guards import prefixes, compile_edits
from trails import trails, count, schedule


def window(block, ids, start, totals):
    paths = defaultdict(dict)
    for j, edits in enumerate(block):
        for p, a, b in edits:
            assert a != b
            paths[p][j] = a, b
    if any(x in paths for p in paths for x in prefixes(p)):
        totals['abstain'] += 1
        return
    totals['groups'] += 1
    n = len(block)
    plans = [fold(e, Counter()) for e in block]
    basis = compile_edits(plans)
    assert basis is not None
    local = {}
    clipped = []
    for p, edges in paths.items():
        initial = next(iter(edges.values()))[0]
        options = list(islice(trails(edges, initial), 257))
        assert options and options[0] == tuple(edges)
        if len(options)>256:
            clipped.append(p)
        local[p] = options[:256]
    totals['paths'] += len(paths)
    totals['clipped'] += len(clipped)
    totals['branch'] += sum(len(words)>1 for words in local.values())
    raw = prod(map(len,local.values()))
    exact, work = count(local, 4096)
    totals['raw'] += raw
    if exact is not None:
        assert exact >= 1
        totals['evaluated'] += work
        totals['compatible'] += exact
    else:
        totals['defer'] += 1
    if raw == 1:
        return
    print('window', start, n, 'raw', raw, 'core', work, 'compatible', exact, 'clipped',len(clipped))
    order = {p: v[0] for p,v in local.items()}
    def verify(candidate):
        totals['attempts'] += 1
        schedule_order = schedule(range(n), candidate.values())
        if schedule_order is None:
            return False
        assert all(tuple(j for j in schedule_order if j in paths[p])==w
                   for p, w in candidate.items())
        assert compile_edits(plans[j] for j in schedule_order)==basis
        delta = [p for p in paths if order[p]!=candidate[p]]
        assert delta
        different = sum([paths[p][j] for j in order[p]] !=
                        [paths[p][j] for j in candidate[p]] for p in delta)
        totals['witness'] += 1
        totals['different_transition_stream'] += bool(different)
        print('witness',start,'n',n,'changed projections',len(delta),
              'different streams',different)
        for p in delta[:3]:
            print(p, order[p], candidate[p])
        print('new order',*[start+j for j in schedule_order])
        return True
    singles=((p,w) for p,choices in local.items() for w in choices[1:])
    for p,w in islice(singles,2048):
        if verify(order|{p:w}):
            return
    for words in islice(product(*local.values()),4096):
        if sum(w!=v for w,v in zip(words,order.values()))>=2:
            if verify(dict(zip(paths,words))):
                return
    if raw<=4096:
        assert exact==1


def main():
    commits=git('rev-list','--reverse','--first-parent',TIP).decode().splitlines()
    changesets=[changes(a,b) for a,b in zip([None]+commits,commits)]
    for size in [8,32,len(commits)]:
        totals=Counter()
        for i in range(0,len(commits),size):
            window(changesets[i:i+size],commits,i,totals)
        print('size',size,dict(totals),flush=True)

if __name__=='__main__':
    main()

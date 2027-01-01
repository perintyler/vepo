"""Offline falsification tests, minimal separating subsets and missing observation queries."""
from index import load, pairs, here
from plain import ordinary
from itertools import combinations, product
import json

db=load()
def rows(q):
    return list(db.execute(q))
raw=rows("select state,pool,probe,result from active where batch='out'")
matrix={(s,p,k):r for s,p,k,r in raw}
assert len(raw)==len(matrix)==112
assert rows('select count(*) from active')==[(144,)]
assert rows("select count(*) from active where result='error'")==[(0,)]
for s,verify,land,moved,replay,ordinary_peer,restored_peer in ordinary():
    got=rows(f"""select verify_rc,land_rc,moved,
          (select observed from active where state='{s}' and pool='shared' and probe='queue_write'),
          (select observed from active where state='{s}' and pool='shared' and probe='queue_preserve')
          from active where state='{s}' and pool='shared' and probe='preserve'""")
    assert got==[(verify,land,moved,ordinary_peer,restored_peer)] and replay==41
print('Conventional transcript extraction agrees in all 4 shared builds (5 fields each).')
print('Archived rows',rows('select count(*) from archive'))
for group in ('probe','tree,probe','binary,probe','binary,pool,probe'):
    print('out conflicts / groups',group,rows(f"""select sum(n>1),count(*) from
    (select count(distinct result) n from active where batch='out' group by {group})"""))
print('Release and debug excluded from pooling. Historical same-named assertions with different results at one stage',
      rows("""select state,probe,group_concat(suite||'='||result) from archive
           where suite in ('Fresh','Warm','Extra','Chain') group by state,probe having count(distinct result)>1"""))
print('Two versions with different raw observations for one pass/fail label in round two',
      rows("""select probe,result,group_concat(state||'/'||pool||'='||observed) from active
           where batch='next' group by probe,result having count(distinct observed)>1"""))
for previous,current in [('M','MP'),('MP','MPL'),('MPL','MPLW'),('W-draft','MPLW')]:
    def ws(k):
        return dict(rows(f"select probe,result from archive where suite='workspace' and state='{k}'"))
    a,b=ws(previous),ws(current)
    print(previous,'->',current,'names added',len(b.keys()-a.keys()),'removed',sorted(a.keys()-b.keys()),
          'status changes',sorted(k for k in a.keys()&b.keys() if a[k]!=b[k]))
# A pairwise covering fraction can miss the sole failure of a real case.
states={(0,0):'B',(1,0):'C',(0,1):'O',(1,1):'CO'}
for parity in (0,1):
    subset=[x for x in product(range(2),repeat=3) if sum(x)%2==parity]
    assert all(len({(x[i],x[j]) for x in subset})==4 for i,j in combinations(range(3),2))
    print('pairwise fraction',parity,[(states[c,o],p,matrix[states[c,o],p,'queue_write'])
          for c,o,f in subset for p in [('shared','new')[f]]])
def smallest(options,goal):
    for size in range(len(options)+1):
        answers=[subset for subset in combinations(options,size)
                 if set().union(*(options[i] for i in subset))>=goal]
        if answers: return answers
    return []
def separate(data):
    arms=sorted({(s,p) for s,p,k in data})
    keys=sorted({k for s,p,k in data})
    pairs=set(combinations(arms,2))
    # Only compare fully observed panels. Missing is never a measured difference.
    assert len(data)==len(arms)*len(keys)
    options={k:{(a,b) for a,b in pairs if data[a+(k,)]!=data[b+(k,)]} for k in keys}
    return smallest(options,pairs)
minima=separate(matrix)
print('Round one shortest pass/fail fingerprints',len(minima),'ties. Example',minima[0])
assert len(minima[0])==3
# Test-set minimization is a different task from checking a new candidate.
later=rows("select state,pool,probe,result,observed from active where batch='next' and state like 'M%'")
status={(s,p,k):r for s,p,k,r,v in later}
effects={(s,p,k):v if k=='late' else r for s,p,k,r,v in later}
assert not separate(status)
print('Later arms, minimum separator using only test status: impossible. With retention and child:',separate(effects))
# Exact coverage of a fixed contract under a fixed harness/environment, one probe-case per unit.
# Each subclaim requires its designated witness. Multiple claims can share a single witness.
requirements={'transition63':['boundary control'],'transition64':['boundary','identity'],
              'late':['old bytes','new launch'],'three_reads':['carry'],
              'cache_becomes_tracked':['tracked wins'],'one_shot_preserved_mtime_capture':['capture'],
              'land_clean':['clean policy'],'land_mutation':['report','block'],'rebase_link':['link']}
assert {k for s,p,k in status}==set(requirements)
contract=set().union(*requirements.values())
def plan(known,goal):
    covered=set().union(*(requirements[k] for k in known))
    return smallest({k:set(v) for k,v in requirements.items() if k not in known},goal-covered)[0]
print('Unseen policy, bounded screen',plan([],{'boundary control','boundary','identity','old bytes','new launch'}))
print('Unseen policy, full panel',plan([],contract))
for s,p in sorted({(s,p) for s,p,k in status}):
    print(s,p,'missing after round two',plan([k for u,v,k in status if (u,v)==(s,p)],contract))
print('Remove one attempt',plan(set(requirements)-{'late'},contract))
events=(here/'out/attempts.jsonl').read_text().splitlines()
for broken in (events[:-1],events+[events[-1]],events[1:]):
    try: list(pairs(broken))
    except AssertionError:continue
    raise AssertionError('accepted corrupt history')
print('Missing finish, duplicate finish and orphan finish rejected.')

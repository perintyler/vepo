"""Transfer a source-only partition to the recorded Vepo pilot, including a restart."""
import json,sys,hashlib
from pathlib import Path
r=Path(__file__).resolve().parent
sys.path[:0]=[str(r/'product'),str(r.parent/'meter')]
from transfer.check import factors
from partition import freeze, Cursor, split, take
from queries import rank, select, pairs
from validator import small,wide
import queries as q
def run():
    data=json.loads((r.parent/'space/run-03/evidence.json').read_text())
    rows=data['oracle_rows']
    axes=sorted(data['mask_bits'],key=data['mask_bits'].get)
    ids=tuple(data['axis_delta_ids'][k]for k in axes)
    binding=(data['axis_delta_ids']['fixture-base'],'pilot-v1','observed-native')+ids
    def canonical(x):
        return (x & ~8) | (4 if x&8 else 0)
    for row in rows:
        if row['outcome']=='conflict':continue
        c=rows[canonical(row['mask'])]
        assert all(row[k]==c[k] for k in ('outcome','facts','fingerprint','verdicts'))
    passing=[x['mask']for x in rows if x['outcome']=='pass']
    canonical_pass=sorted(set(map(canonical,passing)))
    graph=freeze(binding,8,factors())
    space=freeze(binding,8,factors()+[((3,),'PF')])
    assert graph.count==len(passing) and space.count==len(canonical_pass)
    assert len(set(rows[i]['fingerprint']for i in canonical_pass))==space.count
    def drain(c):
        while (step:=take(space,c)) is not None:
            x,c=step
            yield x
    workers=split(Cursor(space,0,space.count),4)
    assignments=[list(drain(c))for c in workers]
    assert sum(assignments,[])==canonical_pass
    first,remaining=take(space,workers[1])
    assert [first]+sum((list(drain(c))for c in split(remaining,3)),[])==assignments[1]
    for i in range(256):
        assert rank(space.graph,i)==sum(x<i for x in canonical_pass)
        assert select(space.graph,i)==(canonical_pass[i] if i<space.count else None)
    for moved in [freeze(binding,8,factors()),freeze(binding[:3]+ids[::-1],8,factors()+[((3,),'PF')])]:
        try:take(moved,workers[0])
        except ValueError:pass
        else:raise AssertionError('accepted stale binding')
    # alias elimination is wrong for a provenance-sensitive check
    assert any(rows[x]['delta_id']!=rows[canonical(x)]['delta_id']for x in passing)
    many=freeze(binding[:3]+ids*16,128,factors(16)+[((8*i+3,),'PF')for i in range(16)])
    assert many.count==space.count**16
    shards=split(Cursor(many,0,many.count),4)
    for c in shards:
        for i in (c.next_rank,c.stop-1):
            x=select(many.graph,i)
            assert rank(many.graph,x)==i and all((x>>(8*j))&255 in canonical_pass for j in range(16))
    return dict(histories=graph.count,source_classes=space.count,assignments=assignments,
        full_source_masks=str(many.count),first_rank_per_worker=[str(c.next_rank)for c in shards])
def validate():
    count=0
    for suite in (small,wide):
        for (n,f,w,o),expect in suite.cases():
            g=freeze(('b','v','e')+tuple(map(str,range(n))),n,f).graph
            actual=[q.select(g,o),q.rank(g,o),q.distances(g,o),q.top_five(g,w),
                    q.opposite(g,w,o),q.pairs(g),q.best_at_distance(g,w,o),q.moments(g,w)]
            assert dict(zip('EFGHIJKL',actual))==expect
            count+=1
    return count
if __name__=='__main__':print(json.dumps(dict(run(),cases=validate()),indent=2))

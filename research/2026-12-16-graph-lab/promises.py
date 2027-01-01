"""Independent bounded search over possible dashboard selections, no code inference."""
import itertools,json

def subsets(seq):
    return [''.join(x) for n in range(len(seq)+1) for x in itertools.combinations(seq,n)]
ids=['P','Q','X','Y','N']
def study(overlap):
    # Distinct, single-purpose card IDs except for one sponsored pin in the control.
    pins='PQ'
    ads='QX' if overlap else 'XY'
    outcomes = subsets(ids)
    def obey(s):
        return ''.join(key for key,ok in [('A',set(pins)<=set(s)), ('B',set(ads)<=set(s)), ('C',len(s)<=3)] if ok)
    feasible={k:[s for s in outcomes if set(k)<=set(obey(s))] for k in subsets('ABC')}
    proposed=['PQ','XY','PXN']
    assert all(s not in feasible['ABC'] for s in proposed)
    assert len(outcomes)==32 and all(feasible[k] for k in subsets('ABC') if k!='ABC')
    if overlap:
        assert feasible['ABC']==['PQX']
    else:
        assert [len(feasible[k]) for k in subsets('ABC')]==[32,8,8,26,2,4,4,0]
    return dict(pins=pins,sponsors=ads,cap=3,proposed=proposed,feasible=feasible,
                checks={s:obey(s) for s in outcomes},classification='missing candidate' if feasible['ABC'] else 'inconsistent within bounded model')
print(json.dumps({'distinct':study(False),'overlap':study(True)},indent=2))

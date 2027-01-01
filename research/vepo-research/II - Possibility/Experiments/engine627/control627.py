from fractions import Fraction
from pathlib import Path
import json
from random import Random
from types import SimpleNamespace
from mixed_callers import choose
from switch_reduction import reduced_maximum
from residual_search import Infeasible

def verify():
    from front621 import instance621
    from ground620 import satisfies,labels
    here=Path(__file__).parent
    inv,K,laws,pay=instance621()
    expected=next(line.split() for line in (here.parent/'reduce625/arc.log').read_text().splitlines() if line.startswith('model mixed 24 '))
    output=json.loads((here/'stage.log').read_bytes())
    for tag,rewards in [('mixed',pay),('median',{})]:
        score,raw,x,active=choose(inv,rewards,optimizer=reduced_maximum)
        assert all(satisfies(c,x) for c in inv.clauses)
        mask=labels(K,x)
        assert all(not mask[r[0]] or any(all(mask[i] for i in proof) for proof in S) for r,S in laws.items())
        if tag=='mixed':
            assert score==Fraction(expected[4])==Fraction(output['objective'])
            assert raw==int(expected[3])==output['numerator']
            assert sorted(active)==output['retained'] and len(active)==329
            assert output['selected']['image']=='055146ad935afc639c5582fe9e5a838c04e09efb407f74bfb8c9e7fc9b0a5135'
            assert output['selected']['formatter']['batch'] and output['selected']['formatter']['recursive']
            assert output['audit']['active']==1993
            assert output['discovery']['grounded']==4566
            assert hex(sum(1<<j for j in x if x[j]))==expected[5]
        else:
            assert raw==int(next(line.split()[3] for line in (here.parent/'frontier621/pack.log').read_text().splitlines() if line.startswith('model base ')))
        print('verified',tag,len(active),float(score))
    try:choose(inv,{},[199,243,924,1286,1601],optimizer=reduced_maximum)
    except Infeasible:print('infeasible')
    else:raise AssertionError()
if __name__=='__main__':verify()

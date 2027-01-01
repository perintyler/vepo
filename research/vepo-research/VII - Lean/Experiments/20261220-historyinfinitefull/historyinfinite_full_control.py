"""Finite projections cover all winners without fresh source vertices."""
from historyinfinite_controls import execute
from historyinterface_cap_control import project
from historykcost_profile_control import realize


def run(where,build=False):
    src="#eval do\n"
    expected=[]
    for k in [2,3]:
        for word in [[0,1],[1,1,0],[0,1,2],[0,0,1,2],[0,0,0,1]]:
            for cap in [k,k-1]:
                t=[realize(p) for p in sorted(project([word],cap))]
                src+=f"  IO.println (HistoryHorizon.testZero 0 {k} 1 {t} {[word]})\n"
                expected.append(project([word],k)<=project([word],cap))
    actual=[x=="true" for x in execute(where,src)]
    assert actual==expected and not all(actual)
    print(len(actual),"zero-budget projection controls,",actual.count(False),"negative")

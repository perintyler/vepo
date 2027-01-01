"""Each single-hit repair set has an explicit decomposition."""
from historybranchhierarchy_repairs_control import expected


def run(where,build=False):
    count=0
    for n in range(9):
        for s in range(1<<n):
            flips={s^1<<i for i in range(n)}
            cross={t for t in range(1<<n) if t&~s and s&~t}
            assert len(flips)==n and not flips&cross
            assert expected(n,{s},{s})==[flips,flips|cross,flips|cross]
            count+=1
    print(count,"one-hit decompositions")

"""Check short words with repetition against the full joint probe pool."""
from historyviewjointbasis_support_control import read,partition,covers,model,combinations_with_replacement


def run(where,build=False):
    pool=read(where,"poolFor",3)
    graphs=[model(3,x) for x in range(8)]
    rows={partition(graphs,w,0,list(range(7))) for d in range(6)
          for w in combinations_with_replacement(range(7),d)}
    assert all(covers(pool,k) for k in rows)
    print(len(rows),"joint partitions covered through length five")

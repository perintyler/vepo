"""Every pair of single erased attempts, including simultaneous loss."""
from ast import literal_eval
from historylosses_tree_control import pre
from historyendpoint_controls import execute


def run(where,build=False):
    src=pre+"""#eval do
  for c in [3,4,5,6] do
    let k := HistoryEndpoint.minimum c 1 1
    for i in List.range' 1 c do
      for j in List.range' 1 c do
        for u in List.range (k+1) do
          for v in List.range (k+1) do
            IO.println (play (HistoryPairRead.bit i) (HistoryPairRead.bit j) [u] [v] 0 (HistoryEndpoint.tester c 1 1 k 0 1))"""
    lines=execute(where,src)
    it=iter(lines)
    for c in [3,4,5,6]:
        k=(c-1).bit_length()+2
        worst=0
        for i in range(1,c+1):
            for j in range(1,c+1):
                for u in range(k+1):
                    for v in range(k+1):
                        ans,qs=literal_eval(next(it))
                        assert ans==int(i==j) and all(1<=q<=2*c+1 for q in qs)
                        assert all(q>=len(qs) or qs[q]==qs[q+1] for q in [u,v])
                        worst=max(worst,len(qs))
        assert worst==k
    assert not list(it)
    print(len(lines),"tree paths including simultaneous and staggered erasures")

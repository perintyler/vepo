"""Fixed list readout with partial erasures."""
from historypairretry_controls import execute
from ast import literal_eval


def run(where,build=False):
    src="""#eval do
  for c in List.range' 1 9 do
    for e in List.range 4 do
      let qs := queries c e 0 1 2
      let scores := List.range' 2 (2*c-1)
      let rs := scores.map fun n =>
        let log := (qs.zipIdx).map fun (L,i) => if i<e then none else some (bit n L)
        (HistoryPairRetry.read c e 0 1 2 log).getD 0
      IO.println (qs,rs)"""
    it=iter(execute(where,src))
    for c in range(1,10):
        for e in range(4):
            qs,rs=literal_eval(next(it))
            assert qs==[q for q in range(4,2*c+2) for _ in range(e+1)]
            assert rs==list(range(2,2*c+1))
    assert not list(it)
    print("36 schedules with erased prefixes and complete recovery")

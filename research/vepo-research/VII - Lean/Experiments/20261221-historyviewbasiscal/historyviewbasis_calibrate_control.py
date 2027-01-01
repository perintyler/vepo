"""Calibrate each sublist of three probes, checking separation separately."""
from historyviewbasis_question_control import queries,test,classes,subsets,execute,literal_eval


def run(where,build=False):
    for f,k in [("detailed",tuple(range(4))),("HistoryCapture.singleton",(1,0,0,0)),
                ("(extra true)",(0,1,1,0))]:
        keys=queries(False)[:2]+[k]
        results=execute(where,f"""#eval do
  for pool in selections probes do
    IO.println (calibrate {f} probes pool).toNat
    IO.println (pool.map fun w => probes.idxOf w)""")
        assert len(results)==16
        for a,js in zip(results[::2],results[1::2],strict=True):
            pool=[keys[j] for j in literal_eval(js)]
            assert int(a)==test(keys,pool)==(classes(keys)==classes(pool))
            if int(a):
                assert len(set(zip(*pool)))==4
    print("24 finite calibrations")

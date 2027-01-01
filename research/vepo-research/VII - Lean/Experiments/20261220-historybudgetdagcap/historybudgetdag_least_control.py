"""Distinguish the two optional values and verify active and inactive cases."""
from historybudgetdag_controls import execute


def run(where,build=False):
    w=[0,1,2,3]
    pair=[0,1]
    cases=[([w],[w]),([pair],[w]),([w,pair],[w]),([],[[]]),([],[w])]
    src="".join(f"#eval ((cutoff 0 0 {t} {s}).getD 99)\n" for t,s in cases)
    src+="".join(f"#eval ((minimum 4 0 {t} {s}).getD 99)\n" for t,s in cases)
    rows=list(map(int,execute(where,src)))
    assert rows==[99,4,99,99,2,2,99,0,0,99],rows
    print("five controls distinguishing absent cutoff and absent minimum")

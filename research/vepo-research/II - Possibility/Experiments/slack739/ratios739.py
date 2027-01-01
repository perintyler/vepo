from pathlib import Path
from ast import literal_eval
from fractions import Fraction
rows=[]
for line in (Path(__file__).parent/"scope.log").read_text().splitlines():
    if line.startswith("ok ") and " 2 (" in line:
        key,c=line[3:].split(" 2 (")
        minfee,a,b,d=literal_eval("("+c.split(")")[0]+")")
        rows.append((Fraction(b,a),key,minfee,a,b,d))
assert len(rows)==19
for ratio,key,fee,a,b,d in sorted(rows):
    print(key,fee,ratio,round(float(ratio),3),a,b,d)

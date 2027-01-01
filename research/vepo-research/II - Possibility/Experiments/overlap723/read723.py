from pathlib import Path
import ast
from collections import Counter
s=Path(__file__).with_name("scope.log").read_text().splitlines()
assert len(s)==52
a,b=Counter(),Counter()
for x,y in zip(s[::2],s[1::2]):
    if x.startswith("ok") and y.startswith("ok"):
        assert x.split(" {")[0][4:]==y.split(" {")[0][4:]
        a.update(ast.literal_eval(x[x.index("{"):]))
        b.update(ast.literal_eval(y[y.index("{"):]))
    elif x.startswith("ok")!=y.startswith("ok"):print(x[:36],y[:36])
print(sum(r.startswith("ok 1") for r in s),sum(r.startswith("ok 0") for r in s))
print(a,b)

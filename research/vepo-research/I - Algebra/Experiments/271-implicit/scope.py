import json
from pathlib import Path
from portfolio import parse
from localchoice import dispatch
from crosscost import alternatives,dot
from tolls import conflicts,protocol,respond
from random import Random
folder=Path(__file__).parent.parent/'264-portfolio'
s,p=[json.loads((folder/(x+'.json')).read_text()) for x in ('workflow','program')]
ps,m,w,t=parse(s)
windows=dispatch(s,p,0)
a,b=windows[158,173],windows[239,281]
from progress import _bits
print([len(r.edges) for r in (a,b)])
print(len(set.intersection(*({f for e in r.edges for f in _bits(m[e])} for r in (a,b)))))

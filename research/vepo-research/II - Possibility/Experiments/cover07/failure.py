# A hidden dependency invalidates identity coverage. Compare two observation worlds.
from cover import keys,project,solve
blocks=[(0,'X','X'),(1,'Y','Z'),(2,'','')]
ids,profiles,_=project(3,blocks,[1])
queries=solve(ids,profiles,0)[0]
assert queries==(0,)
assert keys(blocks,[1],0)==keys(blocks,[1],6)
stable=lambda x: False
context=lambda x: bool(x&2)
assert [stable(x) for x in queries]==[context(x) for x in queries]
assert stable(6)!=context(6)
# The identical acquisition can fail independently after the successful query.
trace=[('ok','X'),('unavailable',None)]
assert trace[0]!=trace[1]
print('unmodeled second line, changing acquisition: cached answer invalid')

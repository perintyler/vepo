from extend698 import *
from contextlib import redirect_stdout
from io import StringIO
import json
with redirect_stdout(StringIO()):
    args=join()
    verify(*args)
    passive=extend(*args)
    p,x,doc,U,opts,Z=args
    choices=[[i,j,k,v,sorted(h)] for i in sorted(U) for j,k,v,h in [opts[i]]]
print(json.dumps(dict(choices=choices,passive=sorted(passive.items())),sort_keys=True,separators=(',',':')))

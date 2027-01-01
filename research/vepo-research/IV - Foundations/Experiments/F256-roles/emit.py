import runpy
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
    cases=runpy.run_path('complete.py')['allcases']
for v,S,q in cases:print((str(v),S,q))

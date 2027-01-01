from joint576 import *
from contextlib import redirect_stdout
from io import StringIO
args=endpoints()
for f,name in [(None,'upper'),(learn,'main'),(investigate,'test'),(joint,'joint')]:
    text=StringIO()
    with redirect_stdout(text):
        U=upper(*args)
        if f:f(*args,U)
    assert text.getvalue()==(Path(__file__).parent/(name+'.log')).read_text()


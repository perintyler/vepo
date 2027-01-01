import selector578,counter578
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
args=selector578.endpoints()
for module,name in [(selector578,"main"),(counter578,"counter")]:
    module.endpoints=lambda:args
    buf=StringIO()
    with redirect_stdout(buf):module.main()
    assert buf.getvalue()==(Path(__file__).parent/(name+'.log')).read_text()


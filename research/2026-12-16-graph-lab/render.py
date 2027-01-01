"""Offline report assembler. Do not run experiments while rendering."""
from pathlib import Path
import json
root=Path(__file__).resolve().parent
data={name:json.loads((root/(name+'.json')).read_text()) for name in ['contracts','order','promises','choices','rollback']}
source=(root/'lab.template').read_text()
assert source.count('__ARCHIVE__')==1
report=source.replace('__ARCHIVE__',json.dumps(data,separators=(',',':')).replace('<',r'\u003c'))
(root/'lab.html').write_text(report)

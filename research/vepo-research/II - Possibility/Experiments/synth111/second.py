import sys,json
from pathlib import Path
from source import fetch
import synthesize
base=Path(__file__).resolve().parent.parent
cache=[(json.loads((base/f/'sources.json').read_bytes()),r) for f,r in zip(('obligations11','search14'),sys.argv[1:3],strict=True)]
def read(pin):
    for index,folder in cache:
        if pin in index:return fetch(index,folder,pin)
    raise KeyError(pin)
synthesize.read_snapshot=read
import io,contextlib
expected=json.loads(Path(__file__).with_name("first.log").read_bytes())
pins=synthesize.pins()
for tag,(a,b) in pins.items():
    out=io.StringIO()
    args=['--pair',tag] if tag!='604' else ['--refs',a,b]
    with contextlib.redirect_stdout(out):
        synthesize.main(args+['--source','0x5','--root','main'])
    row=next(iter(json.loads(out.getvalue()).values()))
    if tag!='021':
        routes=row.pop('routes')
        assert len(routes)==1 and routes[0]['roots']==1
        print(tag,routes)
    assert row==expected[tag]

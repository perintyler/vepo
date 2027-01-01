import sys,json
from pathlib import Path
from source import fetch
import route_dictionary
base=Path(__file__).resolve().parent.parent
cache=[(json.loads((base/f/'sources.json').read_bytes()),r) for f,r in zip(('obligations11','search14'),sys.argv[1:3],strict=True)]
def read(pin):
    for index,folder in cache:
        if pin in index:return fetch(index,folder,pin)
    raise KeyError(pin)
route_dictionary.read_snapshot=read
import dictionaries as d
import route_dictionary as r
import io, contextlib
expected=json.loads(Path(d.__file__).with_name("dictionary_counts.json").read_bytes())
original=r.build
def build(tag,spec,old,new):
    storage=[]
    def parse(*args):
        result=d.source_graph(*args)
        storage.append((args[-1].copy(),result))
        return result
    with patch.object(r,'source_graph',parse):
        t,g,m=original(tag,spec,old,new)
    def reuse(a,b,stats):
        values,result=storage[0]
        for k,v in values.items():stats[k]=v
        return result
    with patch.object(d,'source_graph',reuse):
        assert d.verify(tag,spec,old,new)==expected[tag]
    assert t.d.visits+expected[tag]['work']['edge_visits']<6000000
    def cli(*args):
        out=io.StringIO()
        with patch.object(r,'build',lambda *a:(t,g,m)),contextlib.redirect_stdout(out):
            r.main([tag,*args])
        return json.loads(out.getvalue())
    assert len(cli('--paths'))==t.d.n
    for j in sorted({0,t.primary.size-1,t.size-1}):
        y=cli('--address',str(j))
        assert cli('--member',y['anchor'])==y
        assert y['address']==j
    if t.cells:
        assert cli('--source',y['anchor'],'--root','run_sdk')==y
    assert cli('--source','0','--root','main')['address']==0
    print(tag,t.size,'ok',file=sys.stderr,flush=True)
    return t,g,m
from unittest.mock import patch
r.build=build
r.main(["--verify-all"])

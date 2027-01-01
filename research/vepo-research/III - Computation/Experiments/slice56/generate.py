import sys,hashlib,json,itertools
from pathlib import Path
here=Path(__file__).resolve().parent
dest=Path(sys.argv[1])
for row in (here/'sources.sha').read_text().splitlines():
    sha,name=row.split()
    assert hashlib.sha256((dest/Path(name).name).read_bytes()).hexdigest()==sha
def span(file,a,b):
    t=(dest/file).read_text()
    return t[t.index(a):t.index(b,t.index(a))]
# Keep the actual observation and DFS methods verbatim.
body=span('go_trace.rs','mod steps;','impl Anchor {')
body+=span('go_trace.rs','fn record_mode(','fn observe(')
body+=span('cells.rs','mod rank;','/// Partition all vectors').replace(', Serialize','').replace('#[serde(tag = "status", rename_all = "snake_case")]','')
body+=span('cells.rs','fn record_cell(','pub(in crate::syntax) fn partition')
(dest/'main.rs').write_text((here/'head.rs').read_text()+'\n'+body+'\n'+(here/'tail.rs').read_text())
prior=here.parent/'serial54'
for entry in (prior/'evidence.sha').read_text().splitlines():
    sha,f=entry.split()
    assert hashlib.sha256((prior/f).read_bytes()).hexdigest()==sha
code=(prior/'replay.py').read_text()
exec(code[code.index('def fixture('):code.index('inputs=[')])
data=json.loads((prior/'records.json').read_text())
starts=iter((prior/'observed.txt').read_text().splitlines())
stream=b''
wire=[]
for tag,(menus,v,defaults) in cases.items():
    assert data[tag]['defaults']==defaults
    wire.append(f'{tag} {defaults} {len(v)}')
    for p,a,b in menus:wire.append(f'{p} {a.hex()} {b.hex()}')
    for x,s in v.items():
        stream+=str(len(s)).encode()+b'\n'+s
        log,count,issue=next(starts).split('\t')
        rec=data[tag]['observations'][x]
        assert issue==rec['issue']
        wire.append('\t'.join([x,s.hex(),log,issue,str(rec['w']['steps']),','.join(map(str,rec['rank']))]))
    for mode in ('address','reverse','rank'):
        trace=data[tag]['transcripts'][mode]
        wire.append(str(len(trace)))
        for _,rep,fixed,fresh,issue in trace:
            wire.append('\t'.join([rep,fixed,issue]))
assert next(starts,None) is None and stream==(prior/'inputs.bin').read_bytes()
(dest/'wire').write_text('\n'.join(wire)+'\n')
for name in ['main.rs','wire']:
    b=(dest/name).read_bytes()
    print(name,len(b),hashlib.sha256(b).hexdigest())


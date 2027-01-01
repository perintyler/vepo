from pathlib import Path
import sys,json
lines=Path(sys.argv[1]).read_text().splitlines()
assert len(lines)==16 and lines[2]=='rustc 1.93.1 (01f6ddf75 2026-02-11)'
for i,s in enumerate(lines[3:-1]):
    c,r,rc,e=json.loads(s)
    row,=r['report']['results']
    assert row['status']==('parse_error' if i in (0,2,5,6,7,9) else 'clean')
    assert rc==int(i in (9,11))
    if rc: assert ('expected expression' if i==9 else 'mismatched types') in e
    print(i,repr(c['content']),row['status'],rc)

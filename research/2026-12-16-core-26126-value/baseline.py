"""Facilitator runs this against the disposable exercise store for both groups."""
import subprocess as sp

def edits(a,b):
    rows = sp.check_output(['git','diff','--raw','--no-abbrev','--no-renames',a,b],text=True)
    return {path:change for change,path in (r.split('\t') for r in rows.splitlines())}

l = '2560393c85dbd8b706cf6d3c5878febd177303f3'
f = '724796718c6871eb6ad58380994b3e4f3dbdd971'
x = '0531f20d02ac30c44a11aaceb834f76e1b9f14f9'
y = '75593b360c08cd683912778e7fc81d14daf51ffb'
common = edits(f+'^',f).keys() & edits('5f1b04565b09fe233881db4eb805d4412a2cd7e3',l).keys()
changed = edits(x,y)
latest = edits(x+'^',x)
for p in sorted(common & changed.keys()):
    print(p,changed[p], 'latest edit' if p in latest else '')

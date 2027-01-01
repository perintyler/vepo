from pathlib import Path
import ast
folder=Path(__file__).resolve().parent
lines=(folder/'replay.txt').read_text().splitlines()
py=(folder.parent/'43-floor'/'results.txt').read_text().splitlines()[2:-1]
selection=(folder/'choose.txt').read_text().splitlines()
assert len(lines)==len(py)==len(selection)==15
base=final=saved=0
for a,b,c in zip(lines,py,selection):
    order,u,v,n,old,new,gain=map(int,a.split())
    name=['natural','reverse','sorted'][order]
    prefix=f'{name} {(u,v)} '
    assert b.startswith(prefix) and c.startswith(prefix)
    count,original,prior,_,chain,tree,mask,exact=map(int,b[len(prefix):].split()[:8])
    estimates=ast.literal_eval(c[len(prefix):].split(']')[0]+']')
    assert 106==n==count and old==prior and new==estimates[2]==exact
    base+=old
    final+=new
    saved+=gain
print('old, new, reduction, queries improved',base,final,base-final,saved)

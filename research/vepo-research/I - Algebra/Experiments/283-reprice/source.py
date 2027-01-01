from git_replay import TIP,changes,git,snapshot
from guards import Guard,compile_edits,delete,prefixes,put
rows=git('rev-list','--reverse','--topo-order','--parents',TIP).decode().splitlines()
ids={line.split()[0]:i for i,line in enumerate(rows)}
assert ids[TIP]==len(rows)-1 and len(rows)==469
target=snapshot(TIP)
base=[]
scripts={}
paths=set()
for j,line in enumerate(rows):
    tip,*parents=line.split()
    ps=tuple(ids[p] for p in parents) or (-1,)
    assert all(i<j for i in ps)
    base.append(ps)
    for i in ps:
        edits=changes(rows[i].split()[0] if i>=0 else None,tip)
        scripts[i,j]=edits
        paths.update(p for p,x,y in edits)
        assert len(scripts)+2<=650
def job(i,j):
    return compile_edits([put(p,y,x or Guard.ABSENT) if y else delete(p,x) for p,x,y in scripts[i,j]])
if __name__=='__main__':
    print(TIP,len(base),len(scripts),len(paths),len(target),sum(map(len,scripts.values())))
    print('overlaps',sum(1 for p in paths for key in prefixes(p) if key in paths))

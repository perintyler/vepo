"""Review the last patch of each explicit tip, grouping identical before/after trees."""
import argparse
from sample import git

def find(base,tips,paths):
    def tree(rev):
        return git('rev-parse',rev+'^{tree}')
    start=tree(base)
    groups={}
    for tip in tips:
        tip=git('rev-parse','--verify','--end-of-options',tip+'^{commit}')
        parents=git('show','-s','--format=%P',tip).split()
        if len(parents)!=1:
            print('Skipping root or merge',tip)
            continue
        parent=parents[0]
        key=(tree(parent),tree(tip))
        if key not in groups:
            files=git('diff','--no-renames','--name-only',parent,tip,'--').splitlines()
            hits=set(paths)&set(files)
            if not hits:
                continue
            groups[key]=[sorted(hits),len(files),[]]
        groups[key][2].append((parent!=base,tip))
    rows=[]
    for (before,after),(hits,n,copies) in groups.items():
        copies.sort()
        match='direct' if not copies[0][0] else 'same tree' if before==start else 'inspect base'
        rows.append((-len(hits),before!=start,n,copies,match,hits))
    if not rows:
        print('No related tip patch. Inspect earlier commits if branches have several edits.')
    for count,_,n,copies,match,hits in sorted(rows):
        print(copies[0][1], match, -count,'requested paths of',n,'changed')
        for _,other in copies[1:]:
            print('  duplicate',other)
        print('  '+', '.join(hits))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('base')
    p.add_argument('tips',nargs='+')
    p.add_argument('--path',action='append',required=True)
    a=p.parse_args()
    find(git('rev-parse','--verify','--end-of-options',a.base+'^{commit}'),a.tips,a.path)

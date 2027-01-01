from shortest import shortest
from guards import compile_edits
from git_replay import Index,fold,snapshot,TIP
from verify_prices import history
from collections import Counter
jobs,edges,p=history()
final=snapshot(TIP)
scratch=next(iter(final.values()))
for width in (1,2,4,8,16,32,64,128,len(jobs)):
    index=Index()
    c=Counter()
    for i in range(0,len(jobs),width):
        edits=[e for j in jobs[i:i+width] for e in j]
        plan=fold(edits,Counter())
        s=shortest(plan,scratch)
        assert compile_edits(s.atoms)==plan
        for atom in s.atoms:assert index.execute(atom)
        old,new=dict(plan.inputs),dict(plan.outputs)
        both=len(old.keys()&new.keys())
        c.update(dict(raw=len(edits),roots=len(plan.roots),net=len(plan.updates()),match=s.matching-both,
                      shortest=len(s.atoms),vacant=len(plan.roots)-len(old.keys()|new.keys()),extra=s.overhead))
    assert index.files==final
    print(width,c,index.work['write'])

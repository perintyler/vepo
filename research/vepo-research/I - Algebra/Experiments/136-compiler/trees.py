from compiler import compile_history
from git_replay import Index,fold
from guards import Plan,compose
from collections import Counter
control=None
for bit in (0,1):
    h=compile_history(1,bit,[(0,0,1-2*bit)],3)
    jobs=h.materialize()
    ref=fold([e for job in jobs for e in job],Counter())
    assert ref is not None
    shape=(tuple(map(len,jobs)),tuple((i,j) for i,j,w in h.arcs),ref)
    if control is None:control=shape
    assert control==shape
    amount=sum(map(len,jobs))//2
    for t in (0,1):
        phases=h.encode([t])
        count=0
        total=Plan()
        idx=Index()
        for phase in range(3):
            edits=[e for job,label in zip(jobs,phases) if label==phase for e in job]
            plan=fold(edits,Counter())
            total=compose(total,plan)
            count+=len(plan.roots)
            assert idx.execute(plan)
        assert total==ref and not idx.files
        assert count==amount+h.price(phases)
        print(bit,t,len(jobs),len(h.arcs),amount,h.offset,count,idx.work['write'])

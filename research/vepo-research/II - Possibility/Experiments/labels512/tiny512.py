from labels512 import *
rng=Random(512)
for mode in ('fixed','local','weak'):
    w=Work()
    dag=Labels(w)
    for _ in range(360):
        n=rng.randrange(1,8)
        P={j:{rng.randrange(1<<n):rng.randrange(-2,3) for _ in range(8)} for j in range(rng.randrange(1,6))}
        root=dag.build(P,mode)
        for x in range(1<<n):
            assert dag.run(root,x)==direct(P,x)
    tie=dag.build({0:{0:1,1:-1},1:{}},mode)
    assert [dag.run(tie,x) for x in (0,1)]==[0,1]
    print(mode,len(dag.nodes)-1,dict(w))

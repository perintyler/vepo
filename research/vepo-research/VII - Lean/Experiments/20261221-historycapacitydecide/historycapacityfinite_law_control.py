"""Every directed pair of small graphs, reference solved by assignments."""
from historycapacityfinite_rows_control import trial,cases,decisions,product,box


def run(where,build=False):
    gs=list(cases())
    lo,hi=(0,1),(2,3)
    jobs=[(g,h,1,lo,hi) for g,h in product(gs,repeat=2)]
    out=[]
    for i in range(0,len(jobs),55):
        out.extend(trial(where,jobs[i:i+55]))
    possible=[decisions(c) for c in product(range(3),range(1,6),box(lo,hi))]
    for (i,j),answer in zip(product(range(len(gs)),repeat=2),out,strict=True):
        assert bool(answer)==any(row[i] and not row[j] for row in possible)
    print(len(jobs),"direct comparisons,",sum(map(bool,out)),"verified separators")

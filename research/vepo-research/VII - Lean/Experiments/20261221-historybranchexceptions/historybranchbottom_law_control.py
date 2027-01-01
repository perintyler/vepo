"""Match the exact spectrum of sole collisions with direct responses."""
from historybranchbottom_edge_control import table,model,required


def verify(n,order,gs):
    pairs,rows=table(n,order,gs)
    for p in pairs:
        for k in [1,2]:
            out=set(pairs)
            for row in rows:
                if p in row[k]:
                    out&=row[k]
            expected=required(*p) and bool(k==2 or n==1 or p[0]!=0)
            assert (out=={p})==expected
    return 2*len(pairs)


def run(where,build=False):
    print(sum(verify(n,list(range(n+4)),[model(n,s) for s in range(2**n)])
              for n in range(1,5)),"global collision comparisons")

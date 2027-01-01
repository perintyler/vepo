from fixed635 import *
from ast import literal_eval
def inspect_cases():
    folder=Path(__file__).parent
    doc={}
    for line in (folder/'scan.log').read_text().splitlines():
        if line.startswith("guard "):
            _,r,s,raw=line.split(' ',3)
            doc[int(r),int(s)]=literal_eval(raw.split(" {")[0])
    require(len(doc)==9)
    return doc
def audit(binary,r,s,old,new,guards):
    print("audit",r,s,guards)
    p=build(old,new)
    original=Inventory(p)
    grounded=Grounded(p,binary)
    path=Path(__file__).parent.parent/'windows635'/'fixed.log'
    row,=[line for line in path.read_text().splitlines() if line.startswith(f'data [{r},{s},')]
    _,_,V,C,extra,D,donors=json.loads(row[5:])
    require(set(V)==p.a.source|p.a.gates.keys())
    require(list(map(tuple,C))==list(map(tuple,original.clauses)))
    require(list(map(tuple,C+extra))==list(map(tuple,grounded.clauses)))
    require({j:pair for j,pair in D}=={i:list(p.chunks[i][2:4]) for i in original.older|original.newer})
    for active in donors:
        require(all(satisfies(c,{i:i in active for i in V}) for c in guards))
    original.clauses+=guards
    grounded.clauses+=guards
    t=Translator(original,grounded)
    print("summary",r,s,t.source.total,t.target.total,t.histogram[0],max(t.histogram),t.decoder.seed.bit_count(),t.mapping)
    for i in [0]:
        S,T,j=t.select(i)
        print("indices",i,j,len(S^T),sorted(S-T),sorted(T-S))
        restore(p,t.before,S,original,False)
        restore(p,t.after,T,grounded,True)
    if (r,s)==(16,0):
        saved=json.loads((path.parent.parent/'translate634/native.log').read_text())
        print("original",saved['selected']['target']['image'])
        require(sorted(T)==saved['selected']['retained'])
        require({int(k):v for k,v in saved['distances'].items()}==t.histogram)
    print("pass",r,s)
if __name__=="__main__":
    doc=inspect_cases()
    with reader() as binary:
        for r,s,old,new in cases():
            if doc[r,s]:
                gc.collect()
                try:audit(binary,r,s,old,new,doc[r,s])
                except (AssertionError,KeyError,OverflowError,ValueError) as exc:
                    print("failure",r,s,str(exc),[(Path(t.filename).name,t.lineno) for t in traceback.extract_tb(exc.__traceback__)])

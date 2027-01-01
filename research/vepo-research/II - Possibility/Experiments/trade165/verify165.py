from trade165 import *
def points():
    return {t:json.loads(row) for _,t,row in (line.split() for line in (D/'first.log').read_text().splitlines() if line.startswith("points"))}
def run(folders):
    data=points()
    for t,ids,files in triples(folders):
        w=Work()
        G,cubes,concrete,stats,budget,base,gains=compile3(files,w)
        ok=direct(*files[:2])
        old,new,target=files
        for h,v,m in data[t]:
            assert concrete(m)==h
            selected={p for i,p in enumerate(G.paths) if m>>i&1}
            src={p:files[int(p in selected)].get(p,b'') for p in old.keys()|new.keys()}
            assert ok({p:b for p,b in src.items() if b})
            assert sum(distance(lines(src.get(p,b'')),lines(target.get(p,b'')),budget) for p in sorted(src.keys()|target.keys()))==v
        print(t,len(data[t]),dict(w),budget,flush=True)
if __name__=='__main__':run(sys.argv[1:])

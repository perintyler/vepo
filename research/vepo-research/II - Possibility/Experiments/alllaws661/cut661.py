from unpack660 import *
def seed(p):
    mandatory=fixed(p)
    groups=blocks(p)
    for line in (Path(__file__).parent.parent/'unpinned660/extra.log').read_text().splitlines():
        if line.startswith('witness '):
            key,_,C,_=json.loads(line[8:])
            if tuple(key)==p:groups.append(list(map(tuple,C)))
    for g in groups:
        if len(g)==1:mandatory.update(g)
    return mandatory,set().union(*groups)-mandatory

def requirements(full,group,edges,w):
    ids={}
    representative={}
    left=defaultdict(set)
    right=defaultdict(set)
    for j in sorted(group):
        pair=full.group[j],group[j]
        bit=ids.setdefault(pair,1<<len(ids))
        representative.setdefault(bit,j)
        left[pair[0]].add(bit)
        right[pair[1]].add(bit)
    terms=[]
    for e,t in edges:
        H=[right[b] for b in e]
        w.charge("term",prod(map(len,H)),200000)
        terms.extend((sum(part),t) for part in product(*H))
    tests=defaultdict(set)
    for e in full.edges:
        for part in product(*(left[i] for i in e)):
            v=sum(part)
            w.charge('matches',len(terms))
            matches={t for z,t in terms if z&v==z}
            if frozenset() in matches:continue
            test=frozenset(t for t in matches if not any(z<t for z in matches))
            tests[test].add(tuple(sorted(representative[i] for i in part)))
    return tests

def minimize(candidates,w):
    out=set()
    for c in sorted(candidates,key=lambda r:(len(r),sorted(r))):
        w.charge('subset',len(out))
        if not any(x<=c for x in out):out.add(c)
    return out
def cuts(tests,w):
    seen=defaultdict(set)
    for terms,requests in tests.items():
        family={frozenset()}
        for term in sorted(terms,key=lambda s:(len(s),sorted(s))):
            w.charge('expand',len(family)*len(term),200000)
            family=minimize({z|{t} for z in family for t in term},w)
        for z in family:seen[z].update(requests)
    return {c:sorted(seen[c]) for c in sorted(minimize(seen,w),key=lambda r:(len(r),sorted(r)))}

def refineonce(p,V,F,T,D,G,prior):
    B=F|G
    A,U=seed(p)
    full=Projection(V,sorted(B|T),D)
    w=Work()
    tests=requirements(full,*joint(V,B|A,D,sorted(U),w),w)
    menu=cuts(tests,w)
    print('menu',p,len(A),len(U),len(tests),len(menu),Counter(map(len,menu)),dict(w))
    added=set()
    for c,qs in menu.items():
        rows=sorted(B|(T-c))
        choices=[]
        for q in qs:
            pins={t for j in q for t in D[j]}-{TRUE}
            alt=explain(rows,pins,w)
            if alt is None:break
            more=(alt&T)-A-U
            assert more
            choices.append(more)
        else:
            best=min(choices,key=lambda z:(len(z-added),len(z),sorted(z)))
            added.update(best)
            print('escape',p,sorted(c),len(qs),sorted(best))
    print("more",p,len(added),sorted(added),dict(w))

if __name__=='__main__':
    for args in docs():refineonce(*args)

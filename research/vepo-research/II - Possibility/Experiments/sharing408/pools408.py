from profiles407 import *
def material(names,p):
    groups=defaultdict(list)
    t=tables407(names,p)
    for k,d,h,s in scopes(names,p):
        for x in rows(s):
            e,c=profile(d,h,x)
            if e:
                groups[k,e].append((x&~sum(d.values()),c,t[k][1][x]))
    return groups

def gap(e,group,work):
    pooled=Counter()
    total=0
    for x,c,z in group:
        pooled.update(c)
        total+=z
        work["pool"]+=len(c)
    assert work["pool"]<=40_000_000
    t=learn(e,pooled,0,work)
    v=sum(w*walk(t,s)[0] for s,w in pooled.items())
    assert v>=total
    return v-total

def test(groups):
    work=Counter()
    fails={}
    for (k,e),g in groups.items():
        z=gap(e,g,work)
        if z:
            fails[k,e]=z
    print("groups",len(groups),"multi",sum(len(g)>1 for g in groups.values()),"fail",len(fails),dict(work))
    for (k,e),z in fails.items():
        print(k,e,z,len(groups[k,e]))
    return fails

def paired(names,root):
    a,b=[material(names,p) for label,p in profiles(root,names) if label.endswith("quotes")]
    assert a.keys()==b.keys()
    return a,b,{k:a[k]+[(x|(1<<85),c,z) for x,c,z in b[k]] for k in a}

if __name__=="__main__":
    names,pre=assemble(sys.argv[1])
    for g in paired(names,sys.argv[1]):
        test(g)

from cuts692 import *
def upper():
    line=Path(__file__).with_name('cuts.log').read_text().splitlines()[-1]
    return essential()|{6000+i for i in json.loads(line.split(' ',2)[2].split(' {')[0])}
def search(a,H,V,S):
    e=Sparse(a,V,S)
    used=set()
    w=Work()
    assert not missing(a,H,V,S,w)
    failed=[]
    for b in sorted(S-essential()):
        bad=missing(a,H,V,S-{b},w)
        M=(S-{b})|used
        z=next(e.examples(a,V,M,bad),None)
        if z is None:
            print('no',b-6000,bad)
            failed.append(b)
            continue
        c,x,y=z
        for i in sorted(c-{b}):
            if i not in c:continue
            # Restrict to subsets of c.
            temp={6000+j for j in a.obs}-c|{i}
            z=next(e.examples(a,V,temp,bad),None)
            if z is not None:c,x,y=z
        assert not c&used and c&S=={b}
        used.update(c)
        print('extraPair',b-6000,sorted(i-6000 for i in c),*[sorted(k for k in a.x if a.x[k]!=t[k]) for t in (x,y)])
    print('bounds',len(S)-len(failed),len(S),sorted(i-6000 for i in failed),dict(e.w),dict(w))
if __name__=='__main__':
    a,H,V,_=run()
    search(a,H,V,upper())

"""Check both phases of the witness rule on all short encoded histories."""
from historypreview_compare_control import language,criterion,eligible,fits
from historypreview_need_control import need


def verify(src,dst,f,n,d,ts):
    count=0
    keys=eligible(src,f)
    for t in ts:
        live=set()
        for i,(x,h) in enumerate(t,1):
            assert not h or x in live
            post=keys.intersection(k for k,b in t[:i]) if i<n-d else need(t[i:i+d])
            assert fits(dst,post) and post<=live|{x}
            live=post
            count+=1
    return count


def run(where,build=False):
    src=(1,2,(1,2,3))
    dst=(1,2,(1,2))
    f=(0,1,0)
    total=0
    for n in range(6):
        ts=language(src,f,n)
        for d in range(n+2):
            if criterion(src,dst,f,n,d):
                total+=verify(src,dst,f,n,d,ts)
    print(total,"transitions of two-phase policy with aliases")

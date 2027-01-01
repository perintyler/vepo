"""Check both threshold extremes including the all-missing tie."""
from historybranchrawtest_scan_control import plans,view,model


def run(where,build=False):
    count=changed=0
    for n,s,ws in plans(where,5):
        for t in range(2**n):
            for w in ws:
                _,raw,red=view(model(n,t),w)
                m=sum(1<<i for i in range(n) if i+2 in w)
                if m==s:
                    assert (raw==0)==(m&t==m)
                else:
                    assert (raw==1)==(m&t==0)
                count+=1
                changed+=raw!=red
    assert changed
    print(count,"side checks,",changed,"changed by reduction")

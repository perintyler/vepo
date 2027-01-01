"""Full joint outcome equality from two bits."""
from historybranchraw_charge_control import model,view,words,group,test,partition


def joint(h,w):
    top,raw,red=view(h,w)
    return tuple(top),raw,red


def bits(n,s,w):
    return test(n,s,w),not group(n,w)&s


def run(where,build=False):
    count=third=0
    for n in range(4):
        gs=[model(n,s) for s in range(2**n)]
        for w in words(n,4):
            row=[joint(h,w) for h in gs]
            assert partition(row)==partition(bits(n,s,w) for s in range(2**n))
            assert len(set(row))<=3
            third+=len(set(row))==3
            count+=1
    assert third
    print(count,"joint partitions,",third,"using three outcomes")

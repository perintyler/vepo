"""All raw equality partitions and monotonicity on each single-bit inclusion."""
from historybranchraw_charge_control import model,view,words,test,partition


def run(where,build=False):
    count=changed=0
    for n in range(4):
        gs=[model(n,t) for t in range(2**n)]
        for w in words(n,4):
            bs=[test(n,t,w) for t in range(2**n)]
            assert all(bs[s]>=bs[s|1<<j] for s in range(2**n) for j in range(n))
            obs=[view(h,w)[1] for h in gs]
            assert partition(bs)==partition(obs)
            changed+=partition(bs)!=partition(test(n,t,list(dict.fromkeys(w))) for t in range(2**n))
            count+=1
    assert changed
    print(count,"raw partitions,",changed,"changed by duplicate removal alone")

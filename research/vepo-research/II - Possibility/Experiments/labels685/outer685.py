from inner685 import *
def get():
    t=task()
    first=Path(__file__).with_name('inner.log').read_text().splitlines()[0]
    needed=set(json.loads(first.split(' ',2)[2].split(' {')[0]))
    assert len(needed)==59
    t.seed=needed
    return t
def outer(t):
    for z in [183,735,1484,2116,2119]:
        s={i for i,q in t.a.obs.items() if z in scope(q)}&t.U-t.seed
        bad=t.test(t.U-s)
        print("group",z,sorted(s),sorted(map(sorted,minimal(bad,t.w)))[:6])
    print("work",dict(t.w))
if __name__=='__main__':outer(get())

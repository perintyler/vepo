"""Check the endpoint maximum against all independent assignments."""
from historycapacityinterval_range_control import box,pays,product


def cost(s,w):
    return sum(w[k] for k in s)


def run(where,build=False):
    lo=(0,1,1,2)
    hi=(2,2,4,2)
    rows=[{k for k in range(4) if (1<<k)&i} for i in range(16)]
    for w,v in product(rows,repeat=2):
        tip=tuple(hi[k] if k in w else lo[k] for k in range(4))
        delta=cost(w,tip)-cost(v,tip)
        assert max(cost(w,d)-cost(v,d) for d in box(lo,hi))==delta
        assert (delta<=0)==pays(w,v,lo,hi)
    for d in [(1,1),(2,2)]:
        assert cost({0},d)==cost({1},d)
    assert cost({0},(1,2))<=1<cost({1},(1,2))
    print(len(rows)**2,"corner maxima and one mixed endpoint obstruction")

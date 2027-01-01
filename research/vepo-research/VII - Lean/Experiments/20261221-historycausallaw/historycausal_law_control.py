"""Recognition remains independent of online capacity."""
from historycausal_policy_control import game
from historycausal_branch_control import room,product,ok


def run(where,build=False):
    src=(1,1,(1,1,1))
    total=0
    for f,n,slots in product([(0,1,1),(0,0,1)],range(1,6),[0,1,2]):
        dst=(slots,2,(1,1))
        recognizes=all((x==0)==(f[x]==f[0]) for x in range(3))
        online,_=game(src,dst,f,n)
        assert (online and recognizes)==(room(src,dst,f,n) and f==(0,1,1))
        assert all(ok(src,[(x,False)]) for x in range(3))
        total+=1
    print(total,"history key and prefix combinations")

from total533 import *
def complete():
    for p in leaves():
        if p in [(900,-1326,1787,2109),(-900,-2109,2020)]:
            for g in (1654,-1654):
                if p[0]<0 and g>0:
                    for h in (1652,-1652):yield p+(g,h)
                else:yield p+(g,)
        else:yield p
def verify():
    O,F=setup()
    W=Work()
    peak=total=0
    for p in complete():
        w=Work()
        z=attempt(O,F,p,w)
        print('interval',p,z)
        total+=z
        peak=max(peak,w['peak'])
        W.update(w)
    print('verified',total,log2(total),peak,W['apply'],W['nodes'])
    assert total==int(Path(__file__).with_name('retry.log').read_text().splitlines()[-1].split()[-1])
if __name__=='__main__':verify()

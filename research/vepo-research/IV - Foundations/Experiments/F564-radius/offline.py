from itertools import product
from page_chains import pack
from collections import Counter

layout=pack((8,)*3,3)
page={s:p for p,row in enumerate(layout.pages) for s in row}
first={0,1,5,9,13,6,10,14}
units=3**6*49*18+20000
assert units<=750000
def run(tape):
    seen=set(first)
    for h in range(3):
        if tape[h]>>(3+(h==1)):seen.add(7+4*h)
        elif tape[h+3]&((1<<(3+(h==1)))-1):seen.add(4+4*h)
    assert len(seen)<=11
    def marks(h,side,mask):
        return [i for i in range(8) if page[h,side,i] in seen and mask>>i&1]
    for h in range(3):
        a=marks(h,"A",tape[h])
        b=marks(h,"B",tape[h+3])
        if max(a,default=0)>=min(b,default=8):return True,len(seen)
    return False,len(seen)
def oracle(t):
    return any(a.bit_length()>((b&-b).bit_length()-1) for a,b in zip(t,t[3:]))
mandatory=set()
count=Counter()
peak=0
for bits in product((3,28,224),repeat=6):
    baseline=oracle(bits)
    forced=set()
    for j in range(-1,48):
        t=list(bits)
        if j>=0:t[j//8]^=1<<(j%8)
        observed,n=run(t)
        assert observed==oracle(t),(t,observed)
        count[observed,n]+=1
        if baseline!=observed:
            forced.add(page[j//8%3,"AB"[j//24],j%8])
    peak=max(peak,len(forced))
    mandatory.update(forced)
assert peak==11 and mandatory==set(range(16))-{2,3}
print(peak,sorted(mandatory),sorted(count.items()))
print("units",units)

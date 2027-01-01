words=['0*10','01*1','000*','1*01','10*0','111*','*100','*011']
table={}
for s in words:
    for b in '01':
        t=int(s.replace('*',b),2)
        assert t not in table
        table[t]=3-s.index('*')
def decision(x):
    blocks=[(x>>(4*i))&15 for i in range(4)]
    j=table[sum((b.bit_count()%2)<<i for i,b in enumerate(blocks))]
    return 4*j+table[blocks[j]]
assert 2048*2*20<100000
for x in range(2048):
    j=decision(x)
    assert decision(x^(1<<j))==j
r=.5
for d in range(1,1001):
    if d in [1,2,10,100,1000]:print(d,r)
    r-=r**4/4

from itertools import product
B=list(product((0,1),repeat=8))
L=sum(([('', '0'),(s,'00'+s)] for s in ('','1','','1','','1','','')),[])
A=(2,3,4,5,10,11,12,13)
U=tuple(i for i in range(16) if i not in A)
O=tuple((A+U).index(i) for i in range(16))
rows=[bytes('0000' in ''.join(L[i][(a+b)[j]] for i,j in enumerate(O)) for b in B) for a in B]
assert (len(set(rows)),sum(map(sum,rows)))==(256,55536)
print(len(set(rows)),sum(map(sum,rows)))

from itertools import product
before=[(-2,1),(-1,3)]
after=[(-2,1),(-4,3),(-4,1)]
def ok(m,C):return all(any(m[abs(i)-1]==(i>0)for i in row)for row in C)
for m in product((False,True),repeat=3):
    assert ok(m,before)==ok(m+(m[0],),after)
assert ok([0,0,1,1],after[:-1]) and not ok([0,0,1,1],after)
assert ok([1,1,0,0],after) and not ok([1,1,0],before)
print("8 tied and 2 stage controls")

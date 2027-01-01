from ranks import *
charged["guard"]=95000
charged["rank candidates"]=7*16*16
def both(x):
    assert rank_ok(6,x)
    assert all(i<=U(6,k) for i,k in enumerate(x,1))

review=(7,)+(6,)*4+(5,)*5+(4,3,1)
both(review)
left=(6,5,5,5,4)+(1,)*7
right=(6,5,5,5,4,4,2,1)
assert sorted(left[:5]+tuple(k+1 for k in right[:7])+(1,),reverse=True)==list(review)
assert solve(5,left) and solve(5,right)
print("refuted",review,left,right)
new=(6,)*5+(5,)*6
both(new)
assert U(5,5)==4 and R(5,7)==31
for y in range(6):
    for z in range(7):
        tick("case")
        if y+z<=U(5,5) and y<=U(5,6):
            smallest=(5,)*(5-y)+(4,)*(6-z)
            assert not rank_ok(5,smallest)
print("infeasible",new)
print("charged",charged,charged.total()-95000)

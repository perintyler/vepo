from once248 import *
B=[((i,1),((i+1)%4,2))for i in range(4)]+[((0,1),(2,1))]
S,A=make([[0,1,2]]*4,B)
good=[x for x in product(range(3),repeat=4)if not violation(x,B)]
print(len(good),max(size(route(x,y,A))for x,y in combinations(good,2)),bounds(envelope(S,S,A,Work()))[0])

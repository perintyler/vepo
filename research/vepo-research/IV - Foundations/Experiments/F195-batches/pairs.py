from residual import *
import residual
pairs=[]
for a,b in product(range(2),repeat=2):
    H=((put(put(E,0,0),2,1),put(E,0,b)),(put(E,0,a),put(put(E,0,0),2,1)))
    print('old old',a,b,ok((E,E),H,5))
for a,z in product(range(2),repeat=2):
    H=((put(put(E,0,0),2,1),E),(put(E,0,a),put(E,0,z)))
    print('old new',a,z,ok((E,E),H,6))
print('states',residual.steps+solve.steps)

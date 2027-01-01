from vio590 import *
v=[]
for j in range(4):
    f=lambda m: not(m&1 and m&2) or m&4
    v.append(min(m.bit_count() for m in range(8) if m&j==j and f(m)))
assert v==[0,1,1,3] and v[0]+v[3]>v[1]+v[2]
print('sol',v)
p,R,C,J,H,ix,_=cached()
cert=Certificate(json.loads(Path('research/possibility/retention_proof.json').read_text()),set(ix.reference),C,p.chunks,p.a.total,Work())
e,x=cert.model([1431])
assert cost(p,x)==e and labels(p.chunks,x)[1431]
print('single 1431',(e-ix.loss)/p.a.total,'pnpm reach',not x[2209],'guard',x[1886])

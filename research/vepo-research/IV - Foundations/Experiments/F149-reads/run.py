from fractions import Fraction as F
from reads import Read,Source,run
delta="f5923902bc16cb51ab46e6a71b7ca5cd17bac52e9c3ed06061c714289bd303fb"
sources=tuple(Source(delta,"research/foundations/"+name+".py") for name in ("reads","test_reads","provenance"))
trees=(Read(0,Read(1,False,True),True),Read(0,False,Read(2,False,True)))
response=run(sources,trees,(F(9,10),F(9,10)))
print(response)
assert response.observed==tuple((s,False) for s in sources[:2])
assert response.flags==(False,False)

from fractions import Fraction as F
from reads import Read,Source,run
delta="8dfeb25d394fa44ab8132ba3a4815a184f7c605a6f83bd0db103255a0c400d64"
sources=tuple(Source(delta,"research/foundations/"+name+".py") for name in ("reads","test_reads","provenance"))
trees=(Read(0,Read(1,False,True),True),Read(0,False,Read(2,False,True)))
response=run(sources,trees,(F(9,10),F(9,10)))
print(response)
assert response.observed==tuple((s,False) for s in sources[:2])
assert response.flags==(False,False)

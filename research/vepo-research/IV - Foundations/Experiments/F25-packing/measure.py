import test_packing as unit
import unittest
from functools import partial
from packing import pack, acquire

n=0
def charge():
    global n
    if n>=14500:
        raise RuntimeError("cap")
    n+=1

unit.pack=partial(pack,charge=charge)
unit.acquire=partial(acquire,charge=charge)
result=unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromModule(unit))
print(n)
assert result.wasSuccessful()
for x in [(7,6,6,6,6,5,5,5,5,5,4,3,1),(7,6,6,6,6,5,5,5,5,4,4,4,1),(6,6,6,6,6,6,5,5,5,4,4,4,1)]:
    print(x,pack(x,6,charge=charge),n)

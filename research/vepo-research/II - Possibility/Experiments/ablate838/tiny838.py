from factored_spectrum import FactoredSpectrum
model=dict.fromkeys([1,2,3],False)
chunks=[(0,(j,),1) for j in [1,2]]
base={(1,2,-3)}
loose=base|{(1,2),(-1,-2),(-2,3)}
tight=loose|{(-1,3)}
for F,expected in [(tight,{2:2}),(loose,{1:1,2:1})]:
    a=FactoredSpectrum(model,base,F,{},chunks)
    assert a.counts==expected
    print(a.counts)

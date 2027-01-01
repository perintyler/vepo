"""Compare decodability of two constant responses at the budget boundary."""
from itertools import product
from forknoise_controls import execute


def tapes(n,f,e,b):
    return {t for t in product("01?",repeat=n)
            if t.count("?")<=e and t.count(str(1-b))<=f}


def run(where,build=False):
    src="#eval do\n"
    want=[]
    for f,e in product(range(3),repeat=2):
        n=2*f+e+1
        assert not tapes(n,f,e,0)&tapes(n,f,e,1)
        overlap=tapes(n-1,f,e,0)&tapes(n-1,f,e,1)
        print(f,e,n,min(overlap))
        src+=f"  IO.println (priceA 1 {f} {e},priceF 1 {f} {e})\n"
        want.append(str((n,n)))
    assert execute(where,src)==want
    print("One less always admits a common tape, including the empty tape")

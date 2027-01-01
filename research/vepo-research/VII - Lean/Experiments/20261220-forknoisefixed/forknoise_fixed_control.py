"""Enumerate mixed event tapes and compare every delivered index and bit."""
from itertools import product
from forknoise_controls import execute


def lean(seq):
    return str(seq).lower().replace("'", "")


def script(seq):
    return lean(["."+{"x":"flip","?":"erase",".":"deliver"}[c] for c in seq])


def masks(n,f,e):
    return ["".join(t) for t in product(".x?",repeat=n)
            if t.count("x")<=f and t.count("?")<=e]


def trial(bits,f,e,fixed,seq):
    at=yes=no=0
    got=[]
    for j,bit in enumerate(bits):
        good=0
        for _ in range(2*f+e+1):
            c=seq[at] if at<len(seq) else "."
            at+=1
            value=None if c=="?" else (bit!=(c=="x"))
            got.append((j,value))
            if value is None:
                continue
            if value:
                good+=1
            else:
                no+=1
            if not fixed and good>f:
                break
            if not fixed and no>f:
                return False,got
        yes+=int(good>f)
    return yes==len(bits),got


def show(result):
    b,t=result
    return str(b).lower()+" "+" ".join(str(j)+("?" if v is None else "1" if v else "0") for j,v in t)


pre="""def renderLog (a : Bool × List (Nat × Option Bool)) : String :=
  toString a.1 ++ " " ++ String.intercalate " " (a.2.map fun (i,v) =>
    toString i ++ match v with
    | none => "?"
    | some true => "1"
    | some false => "0")
"""

def verify(where,fixed):
    f=e=1
    bits=[[True,True],[False,True],[True,False],[False,False]]
    n=8 if fixed else 6
    ms=masks(n,f,e)
    cases=[(b,s) for b in bits for s in ms]
    src=pre+f"""#eval do
  for b in {lean(bits)} do
    for events in ([{",".join(script(s) for s in ms)}] : List (List Event)) do
      IO.println (renderLog (ReplyCost.log b 1 1 {lean(fixed)} events))
"""
    lengths=[]
    for line,(b,s) in zip(execute(where,src),cases,strict=True):
        r=trial(b,f,e,fixed,s)
        assert r[0]==all(b) and show(r)==line,(line,r,b,s)
        lengths.append(len(r[1]))
    print(len(cases),fixed,min(lengths),max(lengths),sum(lengths))
    assert max(lengths)==n and (not fixed or min(lengths)==n)


def run(where,build=False):
    verify(where,True)

"""Compare both horizon choices and the single-word price gap."""
from forkdual_root_control import execute,pre,call,check
from forknoise_fixed_control import trial,script,show,pre as logs


def run(where,build=False):
    base=[(2,0),(3,0)]
    dag=base+[(2,1),(1,3)]
    cyc=base+[(0,1),(1,3)]
    cases=[([2,3],g,4,0,k) for g,k in [(dag,2),(dag,3),(cyc,3),(cyc,4)]]
    src=pre+logs+"#eval do\n"+"".join(call(*p) for p in cases)
    src+="  IO.println (ForkOne.price [2,3,4] 1 2)\n"
    expected=[]
    for f,e in [(0,0),(1,1),(2,1),(2,3)]:
        seq="?"*e+"x"*f
        t=trial([True],f,e,True,seq)
        assert t[0] and len(t[1])==2*f+e+1
        expected.append(show(t))
        src+=f"  IO.println (renderLog (ReplyCost.log [true] {f} {e} true {script(seq)}))\n"
    lines=iter(execute(where,src))
    assert [check(lines,*p)[2] for p in cases]==[True,False,True,False]
    assert next(lines)=="2" and list(lines)==expected
    print("Short horizons fail on each domain. Repeated Boolean controls",expected)

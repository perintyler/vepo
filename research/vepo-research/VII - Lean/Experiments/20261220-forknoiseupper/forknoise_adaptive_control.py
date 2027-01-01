"""Exercise early stopping, tight adversaries and a budget breach."""
from forknoise_controls import execute
from forknoise_fixed_control import verify,pre,trial,script,show,lean


def run(where,build=False):
    verify(where,False)
    src=pre+"#eval do\n"
    want=[]
    for bits in ([True],[True,True],[True,False],[False,True]):
        for f,e in ((0,0),(1,1),(3,2)):
            for mask in ("?"*e+"x"*f,"x"*(f+1)):
                result=trial(bits,f,e,False,mask)
                if mask.startswith("?"):
                    if all(bits):
                        assert result[0] and len(result[1])==len(bits)*(f+1)+f+e
                elif all(bits) and mask:
                    assert not result[0]
                src+=f"  IO.println (renderLog (ReplyCost.log {lean(bits)} {f} {e} false {script(mask)}))\n"
                want.append(show(result))
    out=execute(where,src)
    print(out)
    assert out==want

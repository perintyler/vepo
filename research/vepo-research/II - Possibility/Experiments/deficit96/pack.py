from scan import *
y=x0^bit(86)
A=reach_mask(1384,y)
B=reach_mask(2206,y)
S=A&B
assert B&~A==M and A&~B==bset([10,62])
assert r[1384][0]=='main' and r[2206][0]=='run_cached_build'
def proof(fixed):
    if reach_mask(1384,y,U&~fixed,True)&~A:return False
    for v in [1,0]:
        b=y if v else y&~bit(133)
        must=B if v else B&~bit(121)
        if must&~reach_mask(2206,b,U&~(fixed|bit(133))):return False
    return True
def run():
    print('initial',S.bit_count(),proof(S))
    assert proof(S)
    fixed=S
    for b in bits(S):
        if proof(fixed^b):fixed^=b
    assert proof(fixed)
    free=(S^fixed).bit_count()
    print('fixed',fixed.bit_count(),labels(fixed&y),labels(fixed&~y))
    print('free',free,'deficit',2<<free,'bound',4981996002116168838264600729642598400+(2<<free))
    print(counts)
    Path(sys.argv[1],'certificate.json').write_text(json.dumps([y,A,B,S,fixed]))
if __name__=='__main__':run()

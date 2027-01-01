from pathlib import Path
import hashlib
src=(Path(__file__).parent.parent/'views101/test.py').read_bytes()
assert hashlib.sha256(src).hexdigest()=='0fbcc9d7f4bb755901a1772e7056b0721a1d362460d614f2e22bf1a153a2bd8b'
exec(src.decode().split('\nfor k in range(4):')[0])
@lru_cache(None)
def route(xs,F):
    keep=()
    slots=[]
    for x in xs:
        if feasible(keep+(x,),F):
            keep+=(x,)
            slots.append(True)
        else:slots.append(False)
    matched=iter(assign(keep,F))
    return tuple(next(matched) if v else None for v in slots)

@lru_cache(None)
def play(xs,F,history,states,paid,anychoice):
    assert play.cache_info().misses<=2000000
    if any(a>b for a,b in zip(paid,opt(history,F))):return False
    if not xs:return True
    x=xs[0]
    rest=xs[1:]
    ok=[]
    # greedy retention fixes a 0/1 keep pattern. Any admissible first edge
    # that allows a matching of all remaining retained jobs may be chosen.
    plan=route(xs,states)
    tail=tuple(y for y,j in zip(rest,plan[1:]) if j is not None)
    for j in range(-1,len(states)):
        if j>=0 and states[j]>>x&1:continue
        if j>=0 and j and states[j]==states[j-1]:continue
        def write(v):
            return tuple(sorted(states[:j]+(v,)+states[j+1:])) if j>=0 else states
        good=write(1<<x)
        bad=write(0)
        if anychoice and ((j<0)!=(plan[0] is None) or not feasible(tail,good)):continue
        cost=tuple(a+int(j<0 and x==c) for c,a in enumerate(paid))
        win=play(rest,F,history+(x,),good,cost,anychoice) and play(rest,F,history,bad,paid,anychoice)
        if win!=anychoice:return win
        ok.append(win)
    assert ok
    return anychoice
cnt=Counter()
witness={}
for n in range(7):
    for k in range(3):
        for F in combinations_with_replacement(range(8),k):
            simple=all(v.bit_count()<=1 for v in F)
            for xs in product(range(3),repeat=n):
                strong=play(xs,F,(),F,(0,0,0),True)
                assert strong or not simple,(xs,F)
                possible=strong or play(xs,F,(),F,(0,0,0),False)
                cnt[(simple,strong,possible)]+=1
                if not strong:witness.setdefault(possible,(xs,F))
    print(n,cnt,witness,play.cache_info(),flush=True)
    if play.cache_info().misses>440000:break
print('oracle',opt.cache_info(),'plans',route.cache_info())


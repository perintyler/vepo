from functools import cache
def game(sizes,F,terminal):
    @cache
    def solve(states):
        rem=F-states.count(-1)
        c=terminal(states,rem)
        best=(c,c)
        if rem:
            for i,s in enumerate(states):
                if s: continue
                a=solve(states[:i]+(1,)+states[i+1:])
                b=solve(states[:i]+(-1,)+states[i+1:])
                best=(min(best[0],sizes[i]+max(a[0],b[0])),
                      min(best[1],sizes[i]+max(a[1],b[1]-1)))
        return best
    return solve((0,)*len(sizes))

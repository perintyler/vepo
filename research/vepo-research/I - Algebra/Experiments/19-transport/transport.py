from line_order import Hunk
from line_plan import compile_history

base = b'package p\n/*\n\nvar x=0\n\n*/\n\nvar x=0\n\n'
lines = base.splitlines(keepends=True)
ordinary = tuple((0,i) for i in range(len(lines)))
swapped = list(ordinary)
swapped[2:5], swapped[6:9] = swapped[6:9], swapped[2:5]

def edit(names):
    packet = Hunk(tuple(names[2:5]), 1, 2, (b'var x=)\n',))
    return compile_history([(1, [packet])])

def execute(names, patch):
    word = tuple(zip(names, lines))
    assert dict(word)==dict(zip(ordinary, lines))
    out = b''.join(payload for _,payload in patch.apply(word))
    assert len(out)==len(base) and out.count(b'\n')==base.count(b'\n')
    p, = [i for i,(a,b) in enumerate(zip(base,out)) if a!=b]
    return out, p

a,i = execute(ordinary, edit(ordinary))
b,j = execute(swapped, edit(ordinary))
assert i == base.index(b'0') and j == base.rindex(b'0')
assert execute(swapped, edit(swapped))==(a,i)
# A product cell with one constrained position at j, all other positions free.
def check(data, support):
    return all(k != j or data[k]==base[k] for k in support)

assert check(a, range(len(base)))
assert check(b, [i]) and not check(b, [j]) and not check(b,range(len(base)))
print(base, len(base), i, j, a, b)

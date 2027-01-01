"""Count complete one-case frames for the pinned aligned transitions."""
from collections import Counter
import json

from git_line_order import TIP, lines, load, matches
from line_wire import GAP, RANK, OLD, ONE, THREE, _u, apply, decode, encode


def align(old, new):
    before, after = lines(old), lines(new)
    edits = []
    a = b = 0
    for i,j in list(matches(before,after)) + [(len(before),len(after))]:
        if i != a or j != b:
            edits.append((a, i-a, b''.join(after[b:j])))
        a,b = i+1,j+1
    return edits


def measure(regular):
    counts = Counter()
    sizes = Counter()
    wins = Counter()
    for versions in regular.values():
        for (_,source), (_,target) in zip(versions,versions[1:]):
            edits = align(source,target)
            counts['cases'] += 1
            counts['hunks'] += len(edits)
            counts['source'] += len(source)
            counts['target'] += len(target)
            counts['literals'] += sum(len(row[2]) for row in edits)
            common = 1 + len(_u(len(edits))) + sum(
                len(_u(width))+len(_u(len(data)))+len(data) for _,width,data in edits)
            counts['common'] += common
            individual = {}
            for label,mode in [('gap',GAP),('rank',RANK),('old',OLD),('one',ONE),('three',THREE)]:
                wire = encode(source,edits,mode)
                restored = decode(source,wire)
                assert restored == edits
                assert apply(source,restored) == target
                individual[label] = len(wire)
                sizes[label] += len(wire)
            best=min(individual,key=individual.get)
            sizes['best'] += individual[best]
            wins[best] += 1
            counts['rank_smaller'] += individual['rank']<individual['gap']
            counts['rank_larger'] += individual['rank']>individual['gap']
            counts['pin_smaller'] += individual['old']<individual['gap']
    return dict(totals=counts, frame_bytes=sizes, winners_including_ties=wins)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('checks must be enabled')
    _,_,regular,opaque,source=load()
    print(json.dumps(dict(tip=TIP, serial_paths=len(opaque), acquisition=source,
                          **measure(regular)), indent=2))

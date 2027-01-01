from pathlib import Path

src=Path('canonical.py').read_text()
src=src[:src.index('def compile_table')] + '''def compile_table(oracle, table):
    """Canonicalize a mapping of ordered IDs to equally sized distance tuples.

    Accept nonnegative int or Fraction costs, or positive infinity for
    unreachable coordinates. Return active columns and one witness each.
    The interface width and identities must be retained separately.
    """
    if len({len(row) for row in table.values()}) > 1 or any(
        x != inf and (not isinstance(x,(int,Q)) or x < 0)
        for row in table.values() for x in row
    ):
        raise ValueError('expected equal-width nonnegative rational columns')
    scale = lcm(*(x.denominator for row in table.values() for x in row if x != inf))
    scaled = {k:tuple(inf if x == inf else int(x*scale) for x in row)
              for k,row in table.items()}
    signature, witnesses = {}, {}
    for key in sorted(table):
        cell = face(oracle,scaled,key)
        if cell is None:
            continue
        indices,ties,witness = cell
        points = {tuple(table[v][i] for i in indices) for v in ties}
        column = [inf]*len(table[key])
        for i,value in zip(indices,interior(points)):
            column[i] = value
        signature[key] = tuple(column)
        witnesses[key] = witness
    return signature,witnesses


def grow(table, name, parents, width):
    """Append one visible input with globally fresh ID and visible parents.

    Parent numbers are interface indices. Caller checks freshness against
    hidden IDs too. Width increases by one even for a parentless root.
    The output is query-equivalent and may be canonicalized again.
    """
    parents = tuple(parents)
    if width < 0 or name in table or any(len(row) != width for row in table.values()):
        raise ValueError('check interface width and fresh name')
    if any(not isinstance(i,int) or not 0 <= i < width for i in parents):
        raise ValueError('expected visible parent indices')
    result = {}
    for v,column in table.items():
        cost = min((column[i] for i in parents), default=inf)
        result[v] = tuple(column)+(cost+1,)
    result[name] = (inf,)*width+(0,)
    return result


def observe(table, counts):
    """Return (cost, ID) for a positive query or None for no common entry."""
    counts = tuple(counts)
    if not any(counts) or any(not isinstance(n,int) or n < 0 for n in counts):
        raise ValueError('expected nonnegative integer multiplicities with positive sum')
    entries = [(sum(d*n for d,n in zip(row,counts,strict=True) if n),v)
               for v,row in table.items()
               if all(d != inf or not n for d,n in zip(row,counts,strict=True))]
    return min(entries,default=None)
'''
Path('ancestor_basis.py').write_text(src)
check=Path('check.py').read_text().split("if __name__")[0]
check=check.replace('from canonical import','from ancestor_basis import')
test=Path('applied.py').read_text()
check=check.replace('from itertools import product','from itertools import product, combinations, combinations_with_replacement')
check=check.replace('from ancestor_color import Oracle','from ancestor_color import Oracle, World')
check=check.replace('observe, interior','observe, interior, grow')
check+=test[test.index('def subsets'):test.index('def grow')]
check+=test[test.index('def graph'):test.index('if __name__')]
check+='''
def rational():
    table = {0:(2,3), 1:(1,4), 2:(4,1)}
    reduced, _ = compile_table(solver,table)
    assert reduced[0] == (Q(5,2), Q(5,2))
    assert compile_table(solver,reduced)[0] == reduced
    assert observe(reduced,(10**400,10**400)) == (5*10**400,0)
    assert grow({}, 7, [], 0) == {7:(0,)}
    assert compile_table(solver,{1:(inf,inf)}) == ({},{})
    for args in [(table,0,[],2),(table,5,[-1],2),(table,5,[],3)]:
        try:
            grow(*args)
        except ValueError:
            continue
        raise AssertionError(args)


if __name__ == '__main__':
    stats = Counter()
    solver = Oracle(3500)
    try:
        all_binary()
        controls()
        rational()
        run(solver)
    finally:
        solver.close()
'''
Path('test_ancestor_basis.py').write_text(check)

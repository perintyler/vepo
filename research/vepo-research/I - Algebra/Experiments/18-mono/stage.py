from pathlib import Path
s=Path('mono.py').read_text().replace('from itertools import permutations','from graphlib import TopologicalSorter\nfrom itertools import permutations')
s=s.replace('    i: int','''    """Interface indices and cost of a second entrance relative to the first.

    A tail allows additional cost on one copy of this row.
    """
    i: int''')
s=s.replace('    parents: dict\n    colors: dict','''    """Keep inputs immutable during comparison. Edges point to parents."""
    parents: dict[int, tuple[int, ...] | list[int]]
    colors: dict[int, int]

    def __post_init__(self):
        if self.parents.keys() != self.colors.keys() or any(
            not isinstance(v, int) or self.colors[v] not in (0, 1)
            or any(p not in self.parents for p in parents)
            for v, parents in self.parents.items()
        ):
            raise ValueError("expected binary colors and closed integer vertex set")
        TopologicalSorter(self.parents).prepare()  # raises CycleError on a cycle''')
s=s.replace('class Oracle:\n','''class Oracle:
    """Persistent Z3 process for a bounded correctness investigation.

    The LP budget limits calls. No runtime bound for an individual solve.
    Always close this object. Any exception means no equivalence verdict.
    """
''').replace('        self.work = Counter()', '''        if not __debug__:
            raise RuntimeError("solver consistency checks require assertions")
        self.work = Counter()''').replace("        self.send('(exit)')\n        assert self.proc.wait()==0", """        try:
            self.send('(exit)')
        finally:
            self.proc.stdin.close()
            self.proc.stdout.close()
            status = self.proc.wait()
            if status:
                raise RuntimeError(f"Z3 exited with status {status}")""")
s=s.replace('        if self.work[', '''        # Count x, indicator b capped at one, aggregate tail excess z.
        # Compare only rivals reachable on every provisional row.
        if self.work[''',1)
s=s.replace('        kinds=[t for t,', '''        """Find maximum support and restore integrality by common scaling."""
        kinds=[t for t,''')
s=s.replace('                kinds=reduced','''                # Dropped rows can make a previously absent rival reachable.
                kinds=reduced''')
s=s.replace('                assert sum(x*(table', '''                if any(table[t][0][b] == inf for t, _, _ in solution):
                    continue
                assert sum(x*(table''')
s=s.replace('        scores=[v+x*a+z*b for v,a,b in zip(scores,d,s)]','''        scores = [inf if v == inf or a == inf else v + x*a + z*b
                  for v, a, b in zip(scores, d, s)]''')
s=s.replace('    """Inputs are validated DAGs with numeric labels. Return rows and optional rival."""','''    """Return None for equivalence or (rows, probe) for a distinction.

    Each (kind, count, excess) describes count private new query sources
    attached by one edge to interface[kind.i]. For paired kinds attach
    also to interface[kind.j] via 1 + fee edges, adding all excess on one
    copy. If probe=(extra, color), attach every source to a shared new
    root of that color, one edge each plus extra edges for one source.
    Use disjoint private chains, fresh IDs above both old maxima, and issue
    one query containing all sources. See COLOR.md for assumptions and proof.
    """
    interface = tuple(interface)
    if len(set(interface)) != len(interface) or any(
        v not in left.parents or v not in right.parents for v in interface
    ):
        raise ValueError("expected distinct shared interface vertices")''')
s=s.replace('    for one,other in','    # Phase 1. One old vertex cheaper than the entire opposite side.\n    for one,other in')
s=s.replace('    D=max(', '    # Phase 2. Equal old minima, but distinct colors behind the tie rule.\n    D=max(')
s=s.replace('            if fee==0','            # At D=0 the two orientations can carry different excess fees.\n            if fee==0')
Path('ancestor_color.py').write_text(s)

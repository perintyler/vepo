"""Smallest uniform star contexts exposing three-round plans with a >= b."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Witness:
    roots: int
    files_per_root: int
    worst: int
    empty: int

    @property
    def files(self):
        return self.roots * self.files_per_root

    def paths(self, prefix=b'oracle-'):
        for i in range(self.roots):
            for j in range(self.files_per_root):
                yield prefix + str(i).encode() + b'/' + str(j).encode()


def minimum(point, rivals):
    """Expose a distinguished point versus any list of rival profiles.

    Require a >= b >= e and the duplicate designated coordinate throughout.
    Minimize files, then roots, among identical stars in fresh directories.
    """
    rivals = tuple(rivals)
    for x, y, z, f in (point, *rivals):
        if not x >= y >= z == f >= 0 or any(type(j) is not int for j in (x, y, z, f)):
            raise ValueError("expected decreasing integral profiles")
    a, b, e, _ = point
    best = None
    for t in range(1, e+2):
        m = max((a-y + (t+1)*(a-x) + (e-z)//t + 1
                 for x, y, z, _ in rivals if x <= a and z <= e), default=0)
        if m <= a-b and (best is None or (m*t, m) < (best.files, best.roots)):
            best = Witness(m, t, a + m*(t+1), e+m)
    return best


def feasible(point, witness):
    """Best allocation of a uniform context under an arbitrary budget pair."""
    a, b, e, _ = point
    m, t = witness.roots, witness.files_per_root
    spare = witness.worst - m*(t+1) - a
    extra = witness.empty - m - e
    if spare < 0 or extra < 0:
        return False
    early = min(m, spare)
    normal = min(m - early, extra // t)
    return b + m*(t+2) - early*(t+1) - normal <= witness.worst

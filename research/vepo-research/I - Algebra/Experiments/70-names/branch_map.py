"""All signed coordinate correspondences between binary edit programs."""

from collections import defaultdict, deque
from dataclasses import dataclass

from binary_normal import normalize_binary


def _arms(x, y):
    if len(x) != len(y):
        return len(x) > len(y), len(y) > len(x)
    return next((a, b) for a, b in zip(x, y) if a != b)


@dataclass(frozen=True)
class BranchMap:
    """Bit positions follow binary menus only. Fixed menus consume no bit.

    Roles are (class index, arm names), with None for unused bits. Class
    numbers are meaningful only for the same normal form.
    """

    normal: tuple
    roles: tuple

    def transport(self, target):
        """Return one tuple of (destination index, xor bit) per source bit.

        None means no signed permutation can preserve all assignments.
        """
        if self.normal != target.normal:
            return None
        slots = defaultdict(deque)
        for i, (role, arms) in enumerate(target.roles):
            slots[role].append((i, arms))
        result = []
        for role, arms in self.roles:
            j, other = slots[role].popleft()
            result.append((j, int(arms != other)))
        return tuple(result)

    def accepts(self, target, mapping):
        """Check a proposed source-to-target signed permutation exactly."""
        if self.normal != target.normal:
            return False
        seen = set()
        n = len(self.roles)
        for i, (j, flip) in enumerate(mapping):
            if (i >= n or type(j) is not int or not 0 <= j < n or j in seen
                    or type(flip) is not int or flip not in (0, 1)):
                return False
            seen.add(j)
            role, arms = self.roles[i]
            there, other = target.roles[j]
            if role != there or (role is not None and arms[0] != other[flip]):
                return False
        return len(seen) == n


def branch_map(stages):
    """Index ordered binary arms, preserving arbitrary correlated decisions.

    Each stage is an ordered iterable of one or two words. Each pair uses
    its own input bit, zero for its first arm and one for the second.
    """
    stages = tuple(tuple(map(tuple, g)) for g in stages)
    normal = normalize_binary(stages)
    by_gap = defaultdict(deque)
    role = None
    for i, menu in enumerate(normal):
        if len(menu) == 1 or menu == ((), ()):
            continue
        if not i or () not in menu or menu != normal[i - 1]:
            role = i
        a, b = menu
        by_gap[abs(len(a) - len(b))].append(role)
    roles = []
    for menu in stages:
        if len(menu) == 2:
            x, y = menu
            if x == y:
                roles.append((None, None))
            else:
                role = by_gap[abs(len(x) - len(y))].popleft()
                roles.append((role, _arms(x, y)))
    return BranchMap(normal, tuple(roles))

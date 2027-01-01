"""Recover all live file labels under a single stable dependency outage."""


class Unsupported(ValueError):
    """The supplied family or response is outside the recovery contract."""


def _chains(outages):
    # Grow shortest-to-longest chains bottom up. Each node continues
    # through a longest child. Disjoint roots are allowed.
    nodes = sorted(outages, key=lambda m: (m.bit_count(), m))
    chains = []
    for i, node in enumerate(nodes):
        if any(x & node and x & ~node for x in nodes[:i]):
            raise Unsupported("crossing outage sets")
        options = [row for row in chains if not row[-1] & ~node]
        # Only immediate children qualify as continuations. A deeper
        # descendant in an offshoot chain is shorter than its ancestor.
        if options:
            max(options, key=len).append(node)
        else:
            chains.append([node])
    return sorted(chains, key=len, reverse=True)


def design(paths, failures):
    """Return path order, increasing chains and prefix block offsets.

    failures lists affected path sets for individual possible source losses.
    Identical loss sets are coalesced. Every pair must be nested or disjoint.
    """
    paths = tuple(paths)
    if not paths or len(set(paths)) != len(paths):
        raise Unsupported("expected nonempty distinct path identities")
    index = {p: 1 << j for j, p in enumerate(paths)}
    nodes = set()
    for group in failures:
        mask = 0
        for p in group:
            if p not in index:
                raise Unsupported("unknown path")
            mask |= index[p]
        if mask:
            nodes.add(mask)
    chains = _chains(nodes)
    cursor = 0
    offsets = []
    for group in chains:
        offsets.append(cursor)
        cursor += 1 << len(group).bit_length()
    offsets.append(cursor)  # no loss
    return paths, tuple(map(tuple, chains)), tuple(offsets)


def acquire(plan, observe):
    """Return lost paths and all successfully observed payloads.

    observe receives a tuple of paths. It must return a complete dict with
    stable payloads, or None only on a certified anonymous atomic erasure.
    All other errors must raise. See OUTAGES.md for the external promises.
    """
    paths, chains, offsets = plan
    full = (1 << len(paths)) - 1
    labels = {}
    erased = []

    def read(mask):
        if not mask:
            return True
        wanted = tuple(p for j, p in enumerate(paths) if mask >> j & 1)
        result = observe(wanted)
        if result is None:
            erased.append(mask)
            return False
        if not isinstance(result, dict) or result.keys() != set(wanted):
            raise Unsupported("incomplete receipt")
        for p, label in result.items():
            if labels.setdefault(p, label) != label:
                raise Unsupported("payload changed")
        return True

    start, end = 0, len(chains)
    # Most significant bits of the aligned offsets. Every split is a
    # prefix query. Include residual paths of internal nodes as well.
    for bit in reversed(range(offsets[-1].bit_length())):
        if start == end:
            break
        split = next((i for i in range(start, end+1) if offsets[i] >> bit & 1), end+1)
        if split in (start, end+1):
            continue
        prefix = full
        for row in chains[split:]:
            prefix &= ~row[-1]
        if read(prefix):
            start = split
        else:
            end = split - 1

    if start == len(chains):
        lost = 0
        if not chains and not read(full):
            raise Unsupported("unmodeled failure")
    else:
        row = chains[start]
        left, right = 0, len(row)  # one extra dummy index
        while left < right:
            mid = (left + right) // 2
            if read(full ^ row[mid]):
                right = mid
            else:
                left = mid + 1
        if left == len(row):
            raise Unsupported("no consistent outage")
        lost = row[left]

    missing = frozenset(p for j, p in enumerate(paths) if lost >> j & 1)
    if set(paths) - set(labels) != missing or any(not m & lost for m in erased):
        raise Unsupported("inconsistent acquisition trace")
    return missing, labels

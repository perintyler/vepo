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

    def finish(lost):
        missing = frozenset(p for j, p in enumerate(paths) if lost >> j & 1)
        if set(paths) - set(labels) != missing or any(not m & lost for m in erased):
            raise Unsupported("inconsistent acquisition trace")
        return missing, labels

    def nested(row):
        left = 0
        # The largest loss needs a dummy successor unless no paths survive.
        right = len(row) - int(row[-1] == full)
        while left < right:
            mid = (left + right) // 2
            if read(full ^ row[mid]):
                right = mid
            else:
                left = mid + 1
        if left == len(row):
            raise Unsupported("no consistent outage")
        return finish(row[left])

    if not chains:
        return nested((0,))
    if len(chains) == 1:
        return nested((0,) + chains[0])
    if all(len(row) == 1 and row[0].bit_count() == 1 for row in chains):
        # A zero word shares its bucket with absence. On zero history,
        # all other candidate paths have already yielded their labels.
        stable = full ^ sum(row[0] for row in chains)
        index = 0
        for bit in range((len(chains)-1).bit_length()):
            mask = sum(row[0] for j, row in enumerate(chains) if (j >> bit) & 1)
            if not read(mask | stable):
                index |= 1 << bit
        if index >= len(chains):
            raise Unsupported("impossible erasure signature")
        if index:
            if not read(full ^ chains[index][0]):
                raise Unsupported("unexpected additional loss")
            return finish(chains[index][0])
        return finish(0 if read(chains[0][0]) else chains[0][0])

    if len(paths) <= sum(map(len, chains)).bit_length():
        lost = sum(1 << i for i in range(len(paths)) if not read(1 << i))
        if lost and not any(lost in row for row in chains):
            raise Unsupported("unmodeled outage")
        return finish(lost)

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
        return finish(0)
    return nested(chains[start])

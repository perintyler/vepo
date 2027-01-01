"""Canonical products of literal and binary word menus with exact path counts."""

from collections import Counter


def _primitive(word, work):
    """Primitive root via the prefix function."""
    n = len(word)
    lengths = [0] * n
    for i in range(1, n):
        j = lengths[i - 1]
        while j and word[i] != word[j]:
            j = lengths[j - 1]
            work['fallbacks'] += 1
        if word[i] == word[j]:
            j += 1
        lengths[i] = j
    p = n - lengths[-1]
    if n % p:
        return word, 1
    return word[:p], n // p


class _Run:
    """Adjacent powers of one primitive word rotate in lockstep."""

    def __init__(self, root):
        self.root = root
        self.head = 0
        self.counts = [0]

    def rotated(self):
        return self.root[self.head:] + self.root[:self.head]

    def insert(self, exponent):
        if exponent >= len(self.counts):
            self.counts.extend([0] * (exponent + 1 - len(self.counts)))
        self.counts[exponent] += 1


def _literal(stack, x, work):
    moved = []
    while stack and isinstance(stack[-1], _Run):
        run = stack[-1]
        if run.root[run.head] != x:
            break
        moved.append(stack.pop())
        run.head = (run.head + 1) % len(run.root)
        work['rotations'] += 1
    stack.append(frozenset(((x,),)))
    stack.extend(reversed(moved))


def _optional(stack, word, work):
    root, exponent = _primitive(word, work)
    if (not stack or not isinstance(stack[-1], _Run)
            or len(stack[-1].root) != len(root) or stack[-1].rotated() != root):
        stack.append(_Run(root))
        work['runs'] += 1
    stack[-1].insert(exponent)


def normalize_binary(stages, *, work=None):
    """Return a canonical tuple of unordered menus preserving exact counts.

    Each input menu lists one or two finite words of immutable hashable
    tokens. Repeated alternatives count twice. In the result the menu
    ((), ()) represents two copies of the empty word. All other menus
    are frozensets. No output enumeration or token ordering is required.
    """
    if work is None:
        work = Counter()
    stack = []
    doubles = 0
    for stage in stages:
        words = tuple(map(tuple, stage))
        if len(words) not in (1, 2):
            raise ValueError('expected one or two words per stage')
        work['input_tokens'] += sum(map(len, words))
        a = words[0]
        if len(words) == 1 or a == words[1]:
            doubles += len(words) - 1
            for x in a:
                _literal(stack, x, work)
            continue
        b = words[1]
        i = j = 0
        limit = min(len(a), len(b))
        while i < limit and a[i] == b[i]:
            _literal(stack, a[i], work)
            i += 1
        while i + j < limit and a[-1 - j] == b[-1 - j]:
            j += 1
        u, v = a[i:len(a) - j], b[i:len(b) - j]
        if u and v:
            stack.append(frozenset((u, v)))
        else:
            _optional(stack, u or v, work)
        for x in a[len(a) - j:]:
            _literal(stack, x, work)
    out = [((), ())] * doubles
    for item in stack:
        if isinstance(item, _Run):
            root = item.rotated()
            for k, count in enumerate(item.counts):
                if count:
                    out.extend([frozenset(((), root * k))] * count)
        else:
            out.append(item)
    return tuple(out)

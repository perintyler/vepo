"""Feedback scheduling for bounded-action split tests. See SPLIT_POLICY.md."""

from dataclasses import dataclass
from fractions import Fraction

from split_tests import SplitTest, _budget, _rational, make_split_test


def _validate(count, radius, noise, actions):
    budget = _budget(radius, noise)
    if type(count) is not int or count < 1 or 2 * count * radius > 1:
        raise ValueError("catalog must fit disjoint split interiors")
    if type(actions) is not int or actions < 2:
        raise ValueError("expected at least two actions")
    if budget < count:
        raise ValueError("this policy requires digit budget at least catalog size")
    return budget


def _alphabet(count, budget, support):
    if count <= support:
        return 1, budget // count + 1
    return (count + support - 1) // support, budget // support


def _layout(count, budget, support, width):
    group, radix = _alphabet(count, budget, support)
    blocks = 1
    classes = group * radix
    while blocks < width // group and classes < count:
        classes *= group * radix
        blocks += 1
    return group, radix, blocks, (count + classes - 1) // classes


def policy_width(count, radius, noise, actions, rounds):
    """Smallest constant width for this construction, not a global optimum."""
    budget = _validate(count, radius, noise, actions)
    if type(rounds) is not int or rounds < 1:
        raise ValueError("expected positive integer rounds")
    if count == 1:
        return 0
    support = actions - 1
    group, _ = _alphabet(count, budget, support)

    def fits(width):
        size = count
        for _ in range(rounds):
            size = _layout(size, budget, support, width)[-1]
            if size == 1:
                return True
        return False

    # After one group the remaining class fits within the support limit.
    # Thereafter the class-size bound is monotone in the input size.
    low, high = group - 1, group * count.bit_length()
    while high > low + 1:
        mid = (high + low) // 2
        if fits(mid):
            high = mid
        else:
            low = mid
    return high


def _word(index, group, radix, blocks):
    """Sparse (worker, digit) pairs. The first group fixes the common rotation."""
    if group == 1:
        for worker in range(blocks):
            index, digit = divmod(index, radix)
            if digit:
                yield worker, digit
        return
    index, rotation = divmod(index, group)
    for block in range(blocks):
        shift = 0
        if block:
            index, shift = divmod(index, group)
        index, digit = divmod(index, radix)
        yield block * group + (rotation + shift) % group, 1 + digit


Word = tuple[tuple[int, int], ...]


@dataclass(frozen=True)
class SplitRound:
    tests: tuple[SplitTest, ...]
    classes: tuple[tuple[Word, tuple[Fraction, ...]], ...]

    def narrow(self, scores):
        """Decode scores in worker order and return the surviving centers."""
        if type(scores) is not tuple or len(scores) != len(self.tests):
            raise ValueError("expected one score per test")
        digits = (test.decode(score) for test, score in zip(self.tests, scores))
        key = tuple((i, z) for i, z in enumerate(digits) if z)
        for word, centers in self.classes:
            if word == key:
                return centers
        raise ValueError("inconsistent joint response")


def _compile(centers, active, radius, noise):
    # Omit inactive hinges. Include a single zero label when zero is possible
    # so the decoder accepts it without storing a dense worker-by-case matrix.
    if len(active) < len(centers):
        missing = 0
        while missing < len(active) and active[missing][0] == missing:
            missing += 1
        active.insert(missing, (missing, 0))
    return make_split_test(tuple(centers[i] for i, _ in active),
                           tuple(z for _, z in active), radius, noise)


def policy_round(centers, radius, noise, actions, width):
    """Generate tests for current centers. Call again on narrow()'s result."""
    if type(centers) is not tuple or type(width) is not int or width < 0:
        raise ValueError("expected tuple of centers and nonnegative integer width")
    count = len(centers)
    budget = _validate(count, radius, noise, actions)
    centers = tuple(map(_rational, centers))
    if (centers[0] < radius or centers[-1] > 1 - radius
            or any(b - a < 2 * radius for a, b in zip(centers, centers[1:]))):
        raise ValueError("expected ordered disjoint split interiors in [0,1]")
    if count == 1:
        return SplitRound((), (((), centers),))
    group, radix, blocks, _ = _layout(count, budget, actions - 1, width)
    if width < group:
        raise ValueError("width below one complete worker group")
    active = [[] for _ in range(group * blocks)]
    classes = {}
    for i, center in enumerate(centers):
        word = tuple(_word(i, group, radix, blocks))
        classes.setdefault(word, []).append(center)
        for worker, digit in word:
            active[worker].append((i, digit))
    tests = tuple(_compile(centers, row, radius, noise) for row in active)
    return SplitRound(tests, tuple((w, tuple(c)) for w, c in classes.items()))

"""Forecast different texts from uniform length-balanced choices. See DIVERSITY.md."""
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class Forecast:
    samples: int
    expected_texts: Fraction | None


class Menus:
    """Ordered byte-string occurrences. Equal alternatives retain separate ranks."""

    def __init__(self, sites, length):
        self.sites = tuple(tuple(menu) for menu in sites)
        if (type(length) is not int or length < 0
                or any(not menu or not all(isinstance(word, bytes) for word in menu)
                       for menu in self.sites)):
            raise ValueError("expected nonempty menus of bytes and a nonnegative length")
        self.length = length
        self.suffix = [None] * len(self.sites) + [{0: 1}]
        for i in reversed(range(len(self.sites))):
            counts = Counter()
            for word in self.sites[i]:
                for size, ways in self.suffix[i + 1].items():
                    if size + len(word) <= length:
                        counts[size + len(word)] += ways
            self.suffix[i] = counts
        self.total = self.suffix[0].get(length, 0)

    def unrank(self, rank):
        """Return an occurrence-index tuple and the emitted bytes."""
        if type(rank) is not int or not 0 <= rank < self.total:
            raise ValueError("rank outside balanced family")
        indices = []
        words = []
        left = self.length
        for menu, tail in zip(self.sites, self.suffix[1:]):
            for j, word in enumerate(menu):
                count = tail.get(left - len(word), 0)
                if rank < count:
                    indices.append(j)
                    words.append(word)
                    left -= len(word)
                    break
                rank -= count
        return tuple(indices), b"".join(words)

    def multiplicity(self, text):
        """Number of balanced choice vectors emitting these exact bytes."""
        if not isinstance(text, bytes):
            raise ValueError("expected bytes")
        if len(text) != self.length:
            return 0
        current = {0: 1}
        for menu in self.sites:
            nxt = Counter()
            for start, ways in current.items():
                for word in menu:
                    if text.startswith(word, start):
                        nxt[start + len(word)] += ways
            current = nxt
        return current.get(self.length, 0)

    def forecast(self, batch, randrange, *, precision=4, confidence_bits=4,
                 max_samples=10000):
        """Return no estimate if the inverse-sampling threshold has not been reached."""
        if any(type(x) is not int or x < 1
               for x in (batch, precision, confidence_bits, max_samples)):
            raise ValueError("positive integer estimator parameters required")
        total = self.total
        if not total:
            raise ValueError("no balanced choices")
        if batch == 1 or total == 1:
            return Forecast(0, Fraction(1))
        scale = total ** (batch - 1)
        upper = min(batch, total)
        threshold = 6 * precision**2 * (confidence_bits + 1) * upper * scale
        score = 0
        for n in range(1, max_samples + 1):
            _, text = self.unrank(randrange(total))
            m = self.multiplicity(text)
            # The difference of powers is divisible by m.
            score += (total * scale - (total - m) ** batch) // m
            if score >= threshold:
                return Forecast(n, Fraction(score, scale * n))
        return Forecast(max_samples, None)

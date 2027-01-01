"""Offline stopping and scoring for pairwise agreement under a task mixture."""

from dataclasses import dataclass
from fractions import Fraction as F

from stopped_price import _solve


@dataclass(frozen=True, slots=True)
class Action:
    stop_probability: F
    score: F


@dataclass(frozen=True, slots=True)
class Design:
    """Fair reference cost and information, plus a dual upper certificate."""

    rows: tuple[tuple[Action, ...], ...]
    expected_replies: F
    information: F
    upper: F
    dual: tuple[F, ...]

    def after(self, replies: int, yes: int) -> Action:
        """Start by taking one vote. Use only after a reachable, nonempty prefix."""
        if (type(replies) is not int or type(yes) is not int
                or not 1 <= replies <= len(self.rows) or not 0 <= yes <= replies):
            raise ValueError("invalid prefix counts")
        return self.rows[replies - 1][yes]


def _features(t, j, d):
    # Positive even coefficients of (1+z)^j (1-z)^(t-j).
    p = [1, 2*j - t]
    for i in range(1, 2*d):
        p.append(((2*j - t)*p[i] + (i - 1 - t)*p[i-1]) // (i + 1))
    return p[2::2]


def _dot(left, right):
    return sum(x*y for x, y in zip(left, right))


def _response(h, reward, price):
    """Maximize expected terminal reward per reply. Higher prices favor stopping."""
    while True:
        best = {}
        stops = set()
        for t in range(h, 0, -1):
            for j in range(t + 1):
                take = reward[t, j], t
                if t < h:
                    left, right = best[t+1, j], best[t+1, j+1]
                    go = (left[0] + right[0])/2, F(left[1] + right[1], 2)
                    if go[0] - take[0] > price * (go[1] - t):
                        best[t, j] = go
                        continue
                best[t, j] = take
                stops.add((t, j))
        a, b = best[1, 0], best[1, 1]
        ratio = (a[0] + b[0]) / (a[1] + b[1])
        if ratio == price:
            return ratio, stops
        price = ratio


def _flow(h, stops):
    """Fair reach and termination masses per unit of expected cost."""
    incoming = [F(1, 2)]*2
    both = {}
    cost = 0
    for t in range(1, h + 1):
        children = [F(0)]*(t + 2)
        for j, mass in enumerate(incoming):
            stop = mass if t == h or (t, j) in stops else F(0)
            both[t, j] = mass, stop
            cost += stop*t
            children[j] += (mass - stop)/2
            children[j+1] += (mass - stop)/2
        incoming = children
    return {u: (reach/cost, end/cost) for u, (reach, end) in both.items()}


def agreement_design(horizon: int, iterations: int = 24) -> Design:
    """Certify a randomized rule for estimating squared advantage. No votes are requested."""
    if type(horizon) is not int or not 2 <= horizon <= 16:
        raise ValueError("horizon must be an integer from 2 through 16")
    if type(iterations) is not int or not 1 <= iterations <= 128:
        raise ValueError("iterations must be an integer from 1 through 128")
    h, d = horizon, horizon // 2
    flow = _flow(h, set())
    features = {u: _features(*u, d) for u in flow}
    lower = F(0)
    upper = None
    for step in range(iterations):
        matrix = [[F(0) for _ in range(d)] for _ in range(d)]
        for u, (_, end) in flow.items():
            if end:
                for i, x in enumerate(features[u]):
                    for j, y in enumerate(features[u]):
                        matrix[i][j] += end*x*y
        # The full tree always retains positive weight, keeping this block invertible.
        direction = (F(1), *_solve([r[1:] for r in matrix[1:]], [-r[0] for r in matrix[1:]]))
        value = _dot(matrix[0], direction)
        if value > lower:
            lower, primal, winner = value, flow, direction
        rewards = {u: _dot(f, direction)**2 for u, f in features.items()}
        price, response = _response(h, rewards, value)
        if upper is None or price < upper:
            upper, dual = price, direction
        if lower == upper or step + 1 == iterations:
            break
        trial = _flow(h, response)
        flow = {u: tuple(((step+1)*x + 2*y)/(step+3) for x, y in zip(flow[u], trial[u]))
                for u in flow}

    cost = 1 / sum(end for _, end in primal.values())
    rows = []
    for t in range(1, h + 1):
        row = []
        for j in range(t + 1):
            reach, end = primal[t, j]
            score = _dot(features[t, j], winner) / (lower * cost)
            row.append(Action(end / reach, score))
        rows.append(tuple(row))
    return Design(tuple(rows), cost, lower, upper, dual)

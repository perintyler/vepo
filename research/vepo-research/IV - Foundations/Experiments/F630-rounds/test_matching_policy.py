import unittest
from collections import Counter
from fractions import Fraction
from itertools import combinations

from anchor_audit import request, verify
from matching_policy import build


H = tuple(f"{i:064x}" for i in range(9))
OPTIONS = dict(faults=2, stars=5, batches=2, max_work=360)


def reply(decision, errors):
    return tuple(int((a < H[4] <= b) ^ ((a, b) in errors)) for a, b in decision.pairs)


class MatchingTests(unittest.TestCase):
    def test_all_matchings(self):
        edges = list(combinations(H, 2))
        for rounds, expected in enumerate((15, 111, 123), 1):
            policy = build(H, 4, **(OPTIONS | dict(batches=rounds, max_work=540)))
            counts = Counter()
            total = wins = 0
            for a, b in combinations(edges, 2):
                if len(set(a + b)) != 4:
                    continue
                total += 1
                transcript = ()
                decision = policy.decide()
                self.assertEqual(decision.probability, Fraction(expected, 378))
                observed = ()
                while decision.pairs:
                    observed += decision.pairs
                    transcript += (reply(decision, (a, b)),)
                    decision = policy.decide(transcript)
                    if rounds == 2 and len(transcript) == 1:
                        counts[decision.probability] += 1
                self.assertLessEqual(len(transcript), rounds)
                self.assertEqual(len(decision.anchors), 5)
                self.assertEqual(observed, request(H, decision.anchors))
                win = set(a + b) <= {H[i] for i in decision.anchors}
                self.assertEqual(decision.probability, int(win))
                wins += win
            self.assertEqual((total, wins), (378, expected))
            if rounds == 2:
                self.assertEqual(counts, {0: 225, Fraction(1, 15): 45, 1: 108})

    def test_verify_separately(self):
        policy = build(H, 4, **OPTIONS)
        first = policy.decide()
        self.assertEqual(first.next_anchors, (0, 1, 2))
        for errors, expected in [(((H[0], H[1]), (H[3], H[4])), "complete"),
                                 (((H[0], H[1]), (H[3], H[5])), "open")]:
            one = reply(first, errors)
            second = policy.decide((one,))
            self.assertEqual(second.probability, Fraction(1, 15))
            self.assertEqual(second.next_anchors, (3, 4))
            two = reply(second, errors)
            final = policy.decide((one, two))
            result = verify(H, final.anchors, one + two, labels=1, faults=2, max_work=649)
            self.assertEqual(result.status, expected)

    def test_crossing_and_conflict(self):
        policy = build(H, 4, **OPTIONS)
        first = policy.decide()
        crosses = reply(first, ((H[0], H[3]), (H[1], H[8])))
        self.assertEqual(policy.decide((crosses,)).next_anchors, (3, 8))
        for errors in [((H[0], H[3]), (H[1], H[3])),
                       ((H[0], H[3]), (H[1], H[4]), (H[2], H[5]))]:
            one = reply(first, errors)
            d = policy.decide((one,))
            self.assertIsNone(d.probability)
            self.assertFalse(d.pairs)
            with self.assertRaises(ValueError):
                policy.decide((one, ()))

    def test_impossible_unseen(self):
        h = H + (f"{9:064x}", f"{10:064x}", f"{11:064x}")
        p = build(h, 4, faults=3, stars=7, batches=1, max_work=448)
        self.assertIsNone(p.decide((reply(p.decide(), ()),)).probability)

    def test_reject(self):
        for key, value in (("faults", 0), ("stars", 4), ("batches", 0),
                           ("batches", True), ("max_work", 359)):
            with self.assertRaises(ValueError):
                build(H, 4, **(OPTIONS | {key: value}))
        with self.assertRaises(ValueError):
            build(H, 0, **OPTIONS)
        policy = build(H, 4, **OPTIONS)
        for transcript in [[], ((),), ((0,) * 20,), ((True,) * 21,), ((2,) * 21,)]:
            with self.assertRaises(ValueError):
                policy.decide(transcript)

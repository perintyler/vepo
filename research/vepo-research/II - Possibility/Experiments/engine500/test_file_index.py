from collections import Counter
import unittest

from file_index import certify_bytes, compile_index, verify
from spelling_cost import Work
from spelling_files import family
from spelling_layout import optimize


class FileIndexTest(unittest.TestCase):
    def test_moving_and_overlapping_providers(self):
        pairs = [({b"aa", b"x"}, {b"bc"}), (set(), {b"aa"}),
                 ({b"ba"}, {b"bc"}), (set(), set())]
        profile = {1: {b"x": 1}, 2: Counter({b"aa": 2, b"bb": 4, b"ba": 7})}
        work = Work()
        ts, models, menus = family(pairs, set(), profile, work)
        proof = optimize(models, menus, work)
        for origin in (0, 1, 6, 15, proof["origin"]):
            src, size, arrays, i, peak = compile_index(ts, models, menus, 4, origin, work)
            self.assertGreater(verify(src, ts, pairs, set(), menus, origin, i, peak, work,
                                      extra=30), 0)
            # The large-instance two-byte floors do not hold for this fixture.
            with self.assertRaises(ValueError):
                certify_bytes(arrays, size, proof)

    def test_no_negative_samples_or_variable_scores(self):
        pairs = [(set(), set())]
        fixed = {b"ab", b"cd"}
        work = Work()
        ts, models, menus = family(pairs, fixed, {}, work)
        src, _, _, i, peak = compile_index(ts, models, menus, 1, 1, work)
        self.assertEqual(peak, 0)
        verify(src, ts, pairs, fixed, menus, 1, i, peak, work, extra=4)

    def test_second_mask_word(self):
        pairs = [({b"a" * 128}, {b"a" * 127 + b"b"})]
        profile = {128: {b"a" * 128: 1, b"a" * 127 + b"c": 2}}
        work = Work()
        ts, models, menus = family(pairs, set(), profile, work)
        src, _, _, i, peak = compile_index(ts, models, menus, 1, 0, work)
        verify(src, ts, pairs, set(), menus, 0, i, peak, work, extra=4)

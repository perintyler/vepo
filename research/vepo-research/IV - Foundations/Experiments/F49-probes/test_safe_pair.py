from unittest import TestCase

from safe_pair import safe_pair


class TestSafePair(TestCase):
    def test_paths_and_empty_steps(self):
        sites = [(b"", b"a"), (b"bc", b"abc", b"b"), (b"", b"c", b"0"), (b"",)]
        found = safe_pair(sites, 3, 2, masks=[b"a", b"b", b"c0"])
        self.assertEqual({p.text for p in found}, {b"abc", b"ab0"})
        for p in found:
            self.assertEqual(len(p.choices), len(sites))
            self.assertEqual(p.text, b"".join(m[j] for m, j in zip(sites, p.choices)))

    def test_rare_endpoints(self):
        for menu, required in (([b"00", b"02", b"10", b"11"], 1),
                               ([b"00", b"11", b"10", b"12"], 2)):
            pair = safe_pair([menu + menu * 4], 2, 3)
            rare = {x for x in menu if any(sum(y[i] == x[i] for y in menu) == 1
                                           for i in range(2))}
            self.assertEqual(sum(p.text in rare for p in pair), required)

    def test_general_position(self):
        words = [b"000", b"011", b"101", b"110"]
        self.assertIsNone(safe_pair([words], 3, 3))
        self.assertIsNotNone(safe_pair([words], 3, 4))
        self.assertIsNone(safe_pair([[b"a", b"b", b"c"]], 1, 2))
        self.assertIsNone(safe_pair([], 0, 1))

    def test_reject(self):
        for args in (([[b"a", b"ab"], [b"c", b"bc"]], 3, 2),
                     ([], 1, 1), ([[]], 1, 1), ([[b""]], 0, 0),
                     ([["a"]], 1, 1), ([[b"a"]], -1, 2)):
            with self.assertRaises(ValueError):
                safe_pair(*args)
        for masks in ([], [b"z"], [[256]]):
            with self.assertRaises(ValueError):
                safe_pair([[b"a"]], 1, 1, masks=masks)

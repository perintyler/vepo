"""A pinned output may be optimal only within its own physical fiber."""

from types import SimpleNamespace
import unittest
from unittest.mock import patch

from attached_rules import TRUE
import source_nearest
import source_spectrum


class SelectionStatusTest(unittest.TestCase):
    def test_nearest_extra_and_explicit(self):
        # The first two labels must change. The other two can change independently.
        model = dict.fromkeys(range(1, 5), False)
        chunks = [(0, (i, TRUE), 1) for i in model]
        data = "example", set(model), set(), {(1,), (2,)}, {}, chunks, []
        problem = SimpleNamespace(discovery={})
        inventory = SimpleNamespace(discovery={}, parsing={})
        rows = [
            (source_nearest, False, 2, "optimal", "optimal"),
            (source_nearest, True, 3, "selected", "verified"),
            (source_spectrum, False, 4, "selected", "verified"),
        ]
        for module, extra, distance, outer, nested in rows:
            args = SimpleNamespace(model=None, distance=distance, rank=0, last=False,
                                   delay=2, extra_flip=extra, prefer_true=False, compare=True)
            with self.subTest(distance=distance), patch.multiple(
                module, instance=lambda *_: data, read=lambda _: {}, decode=lambda *_: model,
                audit_mask=lambda *_: {"status": "optimal"},
            ):
                result = module.run(problem, inventory, args)
                self.assertEqual(result["distance"], distance)
                self.assertEqual(result["actual"][2], distance)
                self.assertEqual(result["status"], outer)
                self.assertEqual(result["audit"]["status"], nested)


if __name__ == "__main__":
    unittest.main()

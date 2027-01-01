import unittest
from unittest.mock import patch

from observations import recall, record


class ObservationTests(unittest.TestCase):
    def setUp(self):
        self.packet = {"pin": "a" * 64, "targets": {"a.py": ["f"]}, "guards": {"a.py": "1" * 64}}
        mock = patch("observations._validate", side_effect=lambda p: (p, None))
        self.validate = mock.start()
        self.addCleanup(mock.stop)
        self.note = record(self.packet, "suite", "Review the failed check.")

    def test_origin_and_duplicate(self):
        result = recall(self.packet, "suite", [self.note, self.note])
        self.assertEqual(result["observations"], [{"origin": "a" * 64, "text": self.note["text"]}])

    def test_scope_is_a_snapshot_of_names(self):
        roots = self.packet["targets"]["a.py"]
        roots[:] = ["g", "f", "f"]
        note = record(self.packet, "suite", "text")
        roots[:] = ["f", "g"]
        self.assertEqual(len(recall(self.packet, "suite", [note])["observations"]), 1)
        roots[:] = ["g"]
        self.assertEqual(recall(self.packet, "suite", [note, self.note])["observations"], [])
        self.assertEqual(self.note["targets"], {"a.py": ["f"]})

    def test_scopes(self):
        for key, value in (("targets", {"a.py": ["g"]}), ("guards", {"a.py": "2" * 64})):
            packet = {**self.packet, key: value}
            self.assertEqual(recall(packet, "suite", [self.note])["observations"], [])
        self.assertEqual(recall(self.packet, "different", [self.note])["observations"], [])

    def test_moved_origin(self):
        packet = dict(self.packet, pin="b" * 64)
        with patch("observations._guards", return_value=self.packet["guards"]) as guards:
            reply = recall(packet, "suite", [self.note, self.note])
            guards.assert_called_once_with("a" * 64, self.packet["targets"])
            self.assertEqual(reply["pin"], packet["pin"])
            self.assertEqual(reply["observations"][0]["origin"], self.packet["pin"])
        with patch("observations._guards", return_value={}):
            with self.assertRaises(ValueError):
                recall(packet, "suite", [self.note])

    def test_reject_invalid_input(self):
        with self.assertRaises(ValueError):
            record(self.packet, " ", "text")
        with self.assertRaises(ValueError):
            record(self.packet, "suite", "")
        with self.assertRaises(ValueError):
            recall(self.packet, "suite", [dict(self.note, format="other")])
        self.validate.side_effect = ValueError("tampered packet")
        with self.assertRaises(ValueError):
            recall(self.packet, "suite", [self.note])

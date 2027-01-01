"""Tests of current repair cost and subsequent guarantees."""

import unittest

from game import Audit


class AuditTests(unittest.TestCase):
    def test_tied(self):
        status = (True, True, None, False)
        self.assertEqual(Audit([0]*4, 1, 2, status).needed(), 0)
        self.assertEqual(Audit(range(4), 1, 2, status).needed(), 1)

    def test_short(self):
        a = Audit([2, 2], 2, 2, (None, False))
        self.assertEqual(a.needed(), 0)
        self.assertIsNone(a.step([0, 1], lambda i: True))
        self.assertEqual(a.work['queries'], 2)

    def test_hidden(self):
        a = Audit(range(9), 2, 3, [False, False, False] + [None]*6)
        self.assertEqual(a.needed(), 4)
        self.assertEqual(a.repair(lambda i: True), 0)
        self.assertEqual(a.work['queries'], 4)
        self.assertEqual(a.step([0, 1], lambda i: True), 2)
        self.assertEqual(a.work['queries'], 7)
        self.assertIsNone(a.step([2, 3], lambda i: True))
        self.assertEqual(a.work['queries'], 10)

    def test_failure_helps(self):
        a = Audit(range(10), 1, 3)
        self.assertEqual(a.needed(), 10)
        self.assertEqual(a.repair(lambda i: False), 0)
        self.assertEqual(a.work['queries'], 4)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            Audit([0, 1], 2, 1)
        a = Audit([0, 1], 1, 1)
        with self.assertRaises(ValueError):
            a.step([], lambda i: True)
        a.repair(lambda i: True)
        with self.assertRaises(ValueError):
            a.step([0, 1], lambda i: True)
        with self.assertRaises(IndexError):
            a.step([2], lambda i: True)

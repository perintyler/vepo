"""Constructed controls for the patch reader and evidence join."""
import io
from contextlib import redirect_stdout
import unittest
from review import compare, results

P = """diff --git a/f b/f
index abc..def 100644
--- a/f
+++ b/f
@@ -10,2 +10,2 @@ fn f
 x
-y
+z
"""
A = 'a'*40
LOG = f'checked tree {A} expected {A}\ntest foo ... ok\n'


class Controls(unittest.TestCase):
    def check_pair(self, patch):
        with redirect_stdout(io.StringIO()):
            return compare(P,patch)

    def test_offset(self):
        self.assertEqual(self.check_pair(P.replace('10,','20,')), (1,[]))

    def test_context(self):
        self.assertTrue(self.check_pair(P.replace(' x',' w'))[1][0].startswith('REOPEN'))

    def test_duplicate(self):
        hunk = P[P.index('@@'):].replace('10,','20,')
        self.assertTrue(self.check_pair(P+hunk)[1][0].startswith('ABSTAIN'))

    def test_different_edit(self):
        self.assertTrue(self.check_pair(P.replace('+z','+v'))[1][0].startswith('ABSTAIN'))

    def test_truncation(self):
        with self.assertRaises(ValueError):
            self.check_pair(P[:-3])

    def test_green_parent_only(self):
        with self.assertRaises(ValueError):
            results(LOG,'b'*40,['foo'])

    def test_missing(self):
        with self.assertRaises(ValueError):
            results(LOG,A,['foo','bar'])

    def test_mixed(self):
        with self.assertRaises(ValueError):
            results(LOG+'test foo ... FAILED\n',A,['foo'])


if __name__ == '__main__':
    unittest.main(verbosity=2)

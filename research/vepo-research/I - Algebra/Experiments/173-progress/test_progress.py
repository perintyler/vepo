from unittest import TestCase
from guards import Guard, Leaf, compose, delete, put
from progress import Progress

A = Leaf(7, b'a')


class Tag(TestCase):
    def test_return(self):
        x = put(b'x', A, Guard.ABSENT)
        y = put(b'y', A, Guard.ABSENT)
        z = Progress([x, delete(b'x', A), y])
        self.assertEqual(z.index.size, 4)
        self.assertEqual(z.tag(1), z.tag(3))
        self.assertEqual(compose(x, z.repair(z.tag(1))), z.target)
        with self.assertRaises(ValueError):
            z.tag(2)

    def test_transitive(self):
        jobs = [put(b'x', A, Guard.ABSENT), delete(b'x', A), put(b'y', A, Guard.ABSENT)]
        p = Progress(jobs, [(1, 2)])
        self.assertEqual(p.index.size, 3)
        self.assertEqual(p.index.lift(p.tag(7)), 7)

    def test_read_only(self):
        with self.assertRaises(ValueError):
            Progress([put(b'x', A, A)])

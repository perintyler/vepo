import unittest

from localchoice import split,assemble


class Independent(unittest.TestCase):
    def test_trim(self):
        edges = [(-1,0),(-1,1),(0,2),(1,2),(0,3),(2,4)]
        result = split(edges,4)
        self.assertEqual(list(result),[(-1,2),(2,4)])
        self.assertEqual(assemble(result,{}),(0,2,4))
        self.assertEqual(assemble(result,{(-1,2):(-1,1,2)}),(1,2,4))
        with self.assertRaises(ValueError):
            assemble(result,{(-1,2):(-1,2)})

    def test_empty(self):
        self.assertEqual(assemble(split([],-1),{}),())
        with self.assertRaises(ValueError):
            split([],1)

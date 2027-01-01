from graphlib import CycleError
import unittest

from routing import Batch, Routing


class RoutingTests(unittest.TestCase):
    def test_propagation(self):
        graph = Routing(((1, 2, None), (None, 0), (0,)),
                        (((0, 1), (1, 2)), ((0, 1),), ()))
        self.assertEqual(graph.component((0, 0, 0)), ({0}, {0}, {0}))
        self.assertFalse(graph.reachable((0, 0, 0), (2, 1, 0)))

    def test_serial_order(self):
        graph = Routing(((1, None), (None, 0)), (((0, 1),), ((1, 0),)))
        self.assertEqual(graph.batch((0, 0), (1, 1)), Batch((0, 1), False))
        self.assertEqual(graph.batch((1, 1), (0, 0)), Batch((1, 0), False))
        self.assertEqual(graph.batch((1, 1), (1, 1)), Batch((), True))
        self.assertEqual(graph.component((0, 0)), ({0, 1}, {0, 1}))
        with self.assertRaises(CycleError):
            graph.reachable((0, 0), (0, 1))
        with self.assertRaises(CycleError):
            graph.component((0, 1))

    def test_detour(self):
        graph = Routing(((None, 1, None), (0, None)), (((0, 1), (1, 2)), ((0, 1),)))
        self.assertTrue(graph.reachable((0, 0), (2, 0)))
        self.assertFalse(graph.batch((0, 0), (1, 1)).independent)
        with self.assertRaises(ValueError):
            graph.batch((0, 0), (2, 0))

    def test_irrelevant_duplicates(self):
        graph = Routing(((None, None, None),), (((0, 1), (1, 0)),))
        self.assertEqual(graph.component((1,)), ({0, 1},))
        self.assertTrue(graph.batch((1,), (0,)).independent)
        self.assertFalse(graph.reachable((1,), (2,)))

    def test_invalid_graphs(self):
        for targets, edges in [
            ((), ()), (((None,),), ()), (((),), ((),)), (([None],), ((),)),
            (((0,),), ((),)), (((True,),), ((),)), (((-1,),), ((),)),
            (((None,),), (((0, 0),),)), (((None,),), (((0, 1),),)),
            (((None, None),), (((False, 1),),)), (((None,),), ([0],)),
        ]:
            with self.subTest(targets=targets, edges=edges):
                with self.assertRaises(ValueError):
                    Routing(targets, edges)

    def test_invalid_selections(self):
        graph = Routing(((None,),), ((),))
        for bad in ((), [0], (0, 0), (-1,), (True,), (1,)):
            with self.assertRaises(ValueError):
                graph.batch((0,), bad)
            with self.assertRaises(ValueError):
                graph.reachable(bad, (0,))

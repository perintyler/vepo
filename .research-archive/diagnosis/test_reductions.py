from fractions import Fraction as F
from unittest import TestCase

from witness import choose


class ReductionTests(TestCase):
    def test_equal_links_choose_first_and_policy_adapts(self):
        edges = [('z', 'b'), ('a', 'z'), ('z', 'b')]
        costs = dict.fromkeys('abz', 1)
        chances = {'a': F(4, 5), 'b': F(4, 5), 'z': F(1, 3)}

        self.assertEqual(choose(edges, costs, chances, {}), ('a', F(172, 75)))
        self.assertEqual(choose(edges, costs, chances, {'a': 'hit'}), ('b', F(6, 5)))
        for outcome in ('miss', 'unknown'):
            with self.subTest(outcome=outcome):
                self.assertEqual(choose(edges, costs, chances, {'a': outcome}), ('z', F(5, 3)))

    def test_link_symmetry_requires_equal_parameters(self):
        edges = [('a', 'z'), ('b', 'z')]
        costs = dict.fromkeys('abz', 1)
        chances = {'a': F(9, 10), 'b': F(4, 5), 'z': F(1, 3)}
        self.assertEqual(choose(edges, costs, chances, {}), ('b', F(166, 75)))

        costs.update(a=2, z=2)
        chances['a'] = chances['b']
        self.assertEqual(choose(edges, costs, chances, {}), ('b', F(269, 75)))

    def test_equal_parameters_do_not_override_different_links(self):
        edges = [('a', 'z'), ('b', 'z')]
        costs = dict.fromkeys('abz', 1)
        chances = dict.fromkeys('abz', F(1, 2))
        self.assertEqual(choose(edges, costs, chances, {}), ('z', F(2)))

    def test_public_tie_can_favor_nonmandatory_action(self):
        edges = [('z',), ('a', 'z'), ('a', 'b')]
        costs = dict.fromkeys('abz', 1)
        chances = {'a': F(4, 5), 'b': F(1, 2), 'z': F(1, 2)}

        self.assertEqual(choose(edges, costs, chances, {}), ('a', F(11, 5)))
        for outcome in ('hit', 'miss'):
            with self.subTest(outcome=outcome):
                self.assertEqual(choose(edges, costs, chances, {'z': outcome}), ('a', F(6, 5)))

    def test_singleton_and_incident_superset_both_matter(self):
        costs = dict.fromkeys('ab', 1)
        chances = {'a': F(1, 2), 'b': F(3, 4)}
        self.assertEqual(choose([('a',), ('a', 'b')], costs, chances, {}), ('a', F(3, 2)))
        self.assertEqual(choose([('a', 'b')], costs, chances, {}), ('b', F(5, 4)))
        self.assertEqual(choose([('a',)], costs, chances, {}), ('a', F(1)))

    def test_component_order_does_not_control_public_tie(self):
        edges = [('d', 'e'), ('c', 'b'), ('a', 'b'), ('b',)]
        costs = dict.fromkeys('abcde', 1)
        chances = dict.fromkeys('abcde', F(1, 2))
        self.assertEqual(choose(edges, costs, chances, {}), ('b', F(7, 2)))
        self.assertEqual(choose(list(reversed(edges)), costs, chances, {}), ('b', F(7, 2)))

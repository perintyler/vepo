"""Replay the 32,512 exhaustive three-vertex oracle comparisons."""

from fractions import Fraction
from functools import cache
from itertools import combinations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / 'final'))

from witness import choose


VERTICES = 'abz'
PARAMETERS = (
    ((1, 1, 1), (Fraction(1, 2), Fraction(1, 2), Fraction(1, 2))),
    ((1, 2, 2), (Fraction(4, 5), Fraction(4, 5), Fraction(1, 3))),
    ((1, 1, 1), (Fraction(9, 10), Fraction(4, 5), Fraction(1, 3))),
    ((3, 2, 1), (Fraction(1, 4), Fraction(3, 4), Fraction(1, 2))),
)
OUTCOMES = (None, 'hit', 'miss', 'unknown')


def check_family(edges, costs, chances):
    @cache
    def oracle(states):
        findings = {vertex: state for vertex, state in zip(VERTICES, states) if state}
        options = {
            vertex
            for edge in edges
            if all(findings.get(member) != 'hit' for member in edge)
            for vertex in edge
            if vertex not in findings
        }
        if not options:
            return None, Fraction(0)

        values = []
        for vertex in options:
            index = VERTICES.index(vertex)
            hit = oracle(states[:index] + ('hit',) + states[index + 1:])[1]
            miss = oracle(states[:index] + ('miss',) + states[index + 1:])[1]
            probability = chances[vertex]
            value = costs[vertex] + probability * hit + (1 - probability) * miss
            values.append((value, vertex))
        value, vertex = min(values)
        return vertex, value

    comparisons = 0
    for states in product(OUTCOMES, repeat=len(VERTICES)):
        findings = {vertex: state for vertex, state in zip(VERTICES, states) if state}
        expected = oracle(states)
        actual = choose(edges, costs, chances, findings)
        if actual != expected:
            raise AssertionError((edges, costs, chances, findings, actual, expected))
        comparisons += 1
    oracle.cache_clear()
    return comparisons


def main():
    possible_edges = tuple(
        edge
        for size in range(1, len(VERTICES) + 1)
        for edge in combinations(VERTICES, size)
    )
    comparisons = 0
    for cost_values, chance_values in PARAMETERS:
        costs = dict(zip(VERTICES, cost_values))
        chances = dict(zip(VERTICES, chance_values))
        for size in range(1, len(possible_edges) + 1):
            for edges in combinations(possible_edges, size):
                comparisons += check_family(edges, costs, chances)
    print(f'{comparisons:,} oracle comparisons passed')


if __name__ == '__main__':
    main()

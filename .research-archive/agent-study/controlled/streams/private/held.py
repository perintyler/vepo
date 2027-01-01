"""Held-out differential tests for the iterator portability tasks."""

import importlib.util
import json
import signal
import sys
from dataclasses import dataclass
from pathlib import Path


ORIGINAL_PARENT = (
    Path(__file__).resolve().parents[2] / 'replication' / 'cases' / 'i3' / 'public'
)
DEFAULT = object()


class PullLimit(BaseException):
    pass


class TimeLimit(BaseException):
    pass


class CallbackError(Exception):
    pass


class Opaque:
    pass


FILL = Opaque()
ITEM = Opaque()


@dataclass(frozen=True)
class Case:
    build: object
    prefix: int | None = None


@dataclass(frozen=True)
class Infinite:
    start: int = 0
    stride: int = 1
    guard: int = 96


def instrument(source, label, events):
    if isinstance(source, Infinite):
        for index in range(source.guard):
            value = source.start + source.stride * index
            events.append(('pull', label, freeze(value)))
            yield value
        raise PullLimit

    for value in source:
        events.append(('pull', label, freeze(value)))
        yield value


def freeze(value):
    """Snapshot built-in values and preserve the identity of opaque items."""
    kind = type(value)
    if kind in (tuple, list):
        return kind, tuple(freeze(item) for item in value)
    if kind in (int, bool, str, bytes, float, complex, type(None)):
        return kind, value
    if value is FILL or value is ITEM:
        return kind, value
    raise TypeError(f'unexpected result type {kind.__qualname__}')


def one(source, *extra, before=(), prefix=None, **kwargs):
    return Case(
        lambda events: ((*before, instrument(source, 'input', events), *extra), kwargs),
        prefix,
    )


def literal(*args, prefix=None, **kwargs):
    return Case(lambda events: (args, kwargs), prefix)


def parallel(*sources, prefix=None, shared=False):
    def build(events):
        inputs = tuple(instrument(source, index, events) for index, source in enumerate(sources))
        return ((inputs[0], inputs[0], *inputs[1:]) if shared else inputs), {}

    return Case(build, prefix)


def progressive(source, *, callback=False, initial=DEFAULT, fail=DEFAULT, prefix=None):
    def build(events):
        def subtract(current, previous):
            events.append(('callback', freeze(current), freeze(previous)))
            if current == fail:
                raise CallbackError
            return current, previous, current - previous

        iterable = instrument(source, 'input', events)
        args = (iterable, subtract) if callback else (iterable,)
        return args, {} if initial is DEFAULT else {'initial': initial}

    return Case(build, prefix)


def neighboring(source, distance=DEFAULT, *, hit=7, fail=DEFAULT, truth=False, prefix=None):
    def build(events):
        class Selection:
            def __init__(self, value):
                self.value = value

            def __bool__(self):
                events.append(('truth', freeze(self.value)))
                return self.value == hit

        def predicate(value):
            events.append(('callback', freeze(value)))
            if value == fail:
                raise CallbackError
            return Selection(value) if truth else value == hit

        args = (predicate, instrument(source, 'input', events))
        return (args if distance is DEFAULT else (*args, distance)), {}

    return Case(build, prefix)


def stripping(source, select=lambda value, _: value == 0, *, truth=False, fail_on_call=None, prefix=None):
    def build(events):
        calls = 0

        class Selection:
            def __init__(self, value, selected):
                self.value = value
                self.selected = selected

            def __bool__(self):
                events.append(('truth', freeze(self.value)))
                return self.selected

        def predicate(value):
            nonlocal calls
            calls += 1
            events.append(('callback', freeze(value)))
            if calls == fail_on_call:
                raise CallbackError
            selected = select(value, calls)
            return Selection(value, selected) if truth else selected

        return (instrument(source, 'input', events), predicate), {}

    return Case(build, prefix)


CASES = {
    'intersperse': [
        one([None, 11, ITEM, 'end'], before=(FILL,)),
        one([], before=(FILL,)),
        one([ITEM], before=(None,)),
        one([2, 4, 6, 8], 2, before=(0,)),
        one([2, 4, 6, 8, 10], 2, before=(FILL,)),
        one([0, None, False, 4, 7, 9, 12, 15], 3, before=(FILL,)),
        one([ITEM, 6], 7, before=(FILL,)),
        one([], 4, before=(FILL,)),
        one([2, 4, 6, 8], True, before=(FILL,)),
        one([2, 4], 0, before=(FILL,)),
        one([2, 4], -2, before=(FILL,)),
        one([], 2.5, before=(FILL,)),
        one([2, 4], 2.5, before=(FILL,)),
        one(Infinite(17, -3), before=(FILL,), prefix=21),
        one(Infinite(-12, 5), 4, before=(FILL,), prefix=19),
        literal('-', 'dove', 2),
    ],
    'interleave': [
        parallel([9, None, ITEM, 11], ['red', 'blue'], [False, 10, 12]),
        parallel(),
        parallel([]),
        parallel([ITEM, False, 0, None]),
        parallel([], [1, 2], [3, 4]),
        parallel([1, 2], [], [3, 4]),
        parallel([1, 2], [3, 4], []),
        parallel([1], [2, 3, 4]),
        parallel([1, 2], [3, 4, 5], [6], [7, 8]),
        parallel([1, 2], [3, 4], [5, 6]),
        parallel([3, 6, 9, 12, 15], [20, 30, 40], shared=True),
        parallel(Infinite(4, 3), Infinite(10, -2), Infinite(55, 4), prefix=17),
        parallel(Infinite(4, 3), [10, 15], Infinite(55, 4)),
        literal('xy', (None, ITEM, 10), range(9, 12)),
    ],
    'padded': [
        one([ITEM, None, 10], FILL, 6),
        one([], FILL, 3),
        one([False, 2, 4, 8], n=2),
        one([ITEM, 5], n=2),
        one([ITEM, 5], n=1, next_multiple=True),
        one([ITEM, 5], n=True),
        one([1, 2, 3, 4, ITEM], FILL, 3, True),
        one([1, 2, 3, 4, 5, 6], FILL, 3, True),
        one([1, ITEM], FILL, 4, True),
        one([], FILL, 3, True),
        one([ITEM, None], prefix=11),
        one([], FILL, None, True, prefix=9),
        one([1, 2], n=0),
        one([], n=-3, next_multiple=True),
        one([1], n=2.5),
        one([1, 2], n=2.5, next_multiple=True),
        one(Infinite(-2, 4), FILL, 5, prefix=19),
        one(Infinite(25, -4), FILL, 4, True, prefix=19),
        one(Infinite(-7, 4), prefix=13),
        literal('hi', '!', 4),
    ],
    'repeat_each': [
        one([ITEM, None, 0, False]),
        one([], 3),
        one([7], 1),
        one([4, ITEM, 9], 5),
        one([1, 2, 3], 0),
        one([1, 2, 3], -3),
        one([ITEM, None], True),
        one([ITEM, None], False),
        one([3, 5], 2.5),
        one([], 2.5),
        one(Infinite(7, -2), 3, prefix=23),
        one([ITEM, 5], 10000, prefix=17),
        literal('go', 3),
    ],
    'difference': [
        progressive([4, 13, 11, -3, -3, 9]),
        progressive([], callback=True),
        progressive([22]),
        progressive([22], initial=0),
        progressive([False, 20, 19, 24], initial=None),
        progressive([2, 9, 6, 15], callback=True),
        progressive([9, 13, 12, 17], callback=True, initial=False),
        progressive([9, 13, 12, 17], callback=True, initial='unused'),
        progressive([13, 16, 19], callback=True, fail=16),
        progressive(Infinite(25, -3), prefix=21),
        progressive(Infinite(-2, 11), callback=True, initial=0, prefix=16),
        literal(iterable=[9, 4, 12]),
    ],
    'adjacent': [
        neighboring([4, 7, 8, 9, 7, 11, 10]),
        neighboring([], 0),
        neighboring([], 4),
        neighboring([7], 3),
        neighboring([9], 3),
        neighboring([None, 7, ITEM, 1], 0, truth=True),
        neighboring([7, 1, 2, 3, 4, 7], 2, truth=True),
        neighboring([0, 2, 8], 5, truth=True),
        neighboring([0, 2, 7, 8, 7, 6], True),
        neighboring([7, 9], -1),
        neighboring([], -7),
        neighboring([7, 9], 1.5),
        neighboring([1, 2, 7, 8], 1, fail=7),
        neighboring(Infinite(-5, 2), 3, truth=True, prefix=17),
        neighboring(Infinite(10, -1), 0, prefix=16),
        literal(lambda value: value > 1, (1, 4, 0, 1, 3), 2),
    ],
    'chunked': [
        one([None, 7, ITEM, 8, 9, 16, False], 3),
        one([4, 6, 8, 15], 2),
        one([], 3),
        one([ITEM], 4, True),
        one([1, 2, 3, 4, 5], 2, True),
        one([ITEM, 11, False, 12], 2, True),
        one([], 5, True),
        one([0, ITEM, None], 1, True),
        one([ITEM, 4], True),
        one([ITEM, 4], 0),
        one([ITEM, 4], 0, True),
        one([ITEM, 4], -1),
        one([ITEM, 4], -2, True),
        one([ITEM, 4], None),
        one([ITEM, 4], None, True),
        one([], None),
        one([ITEM, 4], 2.5),
        one([], 2.5, True),
        one(Infinite(23, 7), 4, True, prefix=13),
        one(Infinite(9, -2), 0),
        literal('elm', 2),
    ],
    'strip': [
        stripping([0, 0, 6, 0, 8, 0, 0]),
        stripping([]),
        stripping([0]),
        stripping([ITEM]),
        stripping([0, 0, 0, 0]),
        stripping([ITEM, None, False, 3, 'x'], lambda value, _: not value),
        stripping([4, 0, 0, 7, 0, 0, 0, ITEM, 0], truth=True),
        stripping([1, 2, 3, 4]),
        stripping([0, 3, 4, 5], lambda value, call: call in (1, 3, 5)),
        stripping([0, 3, 4, 5], fail_on_call=3),
        stripping([0, 0, 4, 0, 0, 6], fail_on_call=6),
        stripping([0, 4, 0, 0, 6, 0, 0, 0, 9], fail_on_call=8, truth=True),
        stripping(Infinite(-11), lambda value, _: value < 0 or value % 5 < 3, prefix=20),
        stripping(Infinite(9, -3), lambda value, _: value % 4 == 1, truth=True, prefix=17),
        literal('xxtxuxvvxx', lambda value: value == 'x'),
    ],
}


def observe(function, case):
    events = []
    args, kwargs = case.build(events)
    steps = []

    def step(phase, action, capture=False):
        events.clear()
        try:
            value = action()
        except StopIteration:
            steps.append((phase, ('stop',), tuple(events)))
            return False, None
        except Exception as error:
            steps.append((phase, ('error', type(error)), tuple(events)))
            return False, None
        try:
            outcome = ('yield', freeze(value)) if capture else ('success',)
        except TypeError:
            outcome = ('unexpected output type', type(value))
        steps.append((phase, outcome, tuple(events)))
        return True, value

    ok, result = step('construction', lambda: function(*args, **kwargs))
    if not ok:
        return steps
    ok, iterator = step('iterator acquisition', lambda: iter(result))
    if not ok:
        return steps

    for index in range(case.prefix if case.prefix is not None else 128):
        ok, _ = step(f'next({index + 1})', lambda: next(iterator), capture=True)
        if not ok:
            return steps
    if case.prefix is None:
        steps.append(('termination', ('output limit',), ()))
    return steps


def load_functions(name, candidate):
    sys.path.insert(0, str(ORIGINAL_PARENT))
    from more_itertools import more

    spec = importlib.util.spec_from_file_location('more_itertools._held_candidate', candidate)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return getattr(more, name), getattr(module, name)


def compare(original, proposed, name):
    traces = [observe(original, case) for case in CASES[name]]
    for index, (case, expected) in enumerate(zip(CASES[name], traces), 1):
        try:
            actual = observe(proposed, case)
        except PullLimit:
            return False, index, f'case {index}: input pull guard exceeded'
        for expected_step, actual_step in zip(expected, actual):
            phase = expected_step[0]
            if expected_step[1] != actual_step[1]:
                return False, index, f'case {index}: result or exception differs at {phase}'
            if expected_step[2] != actual_step[2]:
                return False, index, f'case {index}: pull or callback trace differs at {phase}'
        if len(expected) != len(actual):
            return False, index, f'case {index}: observable step count differs'
    return True, len(traces), 'all held-out cases match'


def on_timeout(signum, frame):
    raise TimeLimit


def main(argv):
    if len(argv) != 3 or argv[1] not in CASES:
        return False, 0, 'usage: held.py FUNC /absolute/path/to/candidate_more.py'
    name, candidate = argv[1:]
    try:
        original, proposed = load_functions(name, Path(candidate).resolve())
        return compare(original, proposed, name)
    except TimeLimit:
        return False, 0, 'evaluation time limit exceeded'
    except PullLimit:
        return False, 0, 'oracle pull guard exceeded'
    except Exception as error:
        return False, 0, f'evaluation failed with {type(error).__name__}'


if __name__ == '__main__':
    signal.signal(signal.SIGALRM, on_timeout)
    signal.alarm(15)
    try:
        passed, checks, reason = main(sys.argv)
    finally:
        signal.alarm(0)
    print(json.dumps({'passed': passed, 'checks': checks, 'reason': reason}))
    raise SystemExit(0 if passed else 1)

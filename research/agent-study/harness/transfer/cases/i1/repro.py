from more_itertools import replace


def reproduce():
    result = list(replace(iter(()), lambda *items: False, ['substitute'], window_size=3))
    assert result == []

from more_itertools import bucket


class AllowedKeys(set):
    def __call__(self, value):
        return value in self


def reproduce():
    groups = bucket(['a1', 'b1'], key=lambda item: item[0], validator=AllowedKeys())
    assert 'b' not in groups

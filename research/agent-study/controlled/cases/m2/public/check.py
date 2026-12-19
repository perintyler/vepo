import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from more_itertools import all_unique


class FoldCase:
    def __len__(self):
        return 0

    def __call__(self, value):
        return value.casefold()


def main():
    assert all_unique(iter(['Elm', 'Oak']))
    assert not all_unique(iter(['Elm', 'Oak', 'elm']), key=str.casefold)
    assert not all_unique(iter(['Elm', 'Oak', 'elm']), key=FoldCase())
    print('all_unique checks passed.')


if __name__ == '__main__':
    main()

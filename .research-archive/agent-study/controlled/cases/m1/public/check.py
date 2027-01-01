import subprocess
import sys
from pathlib import Path


def main():
    public = Path(__file__).resolve().parent
    if not (public / 'repro.py').is_file():
        print('Add repro.py with a reproduce() function.')
        return 1
    runner = """
import sys

sys.path.insert(0, sys.argv[1])
from repro import reproduce

try:
    reproduce()
except AssertionError:
    sys.exit(30)
"""
    try:
        result = subprocess.run(
            [sys.executable, '-IB', '-c', runner, str(public)], timeout=10
        )
    except subprocess.TimeoutExpired:
        print('The reproducer timed out.')
        return 1
    if result.returncode != 30:
        print('The reproducer must raise AssertionError on this revision.')
        return 1
    print('The reproducer raised AssertionError on this revision.')
    return 0


if __name__ == '__main__':
    sys.exit(main())

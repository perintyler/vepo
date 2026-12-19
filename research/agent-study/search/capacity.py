import sys
from pathlib import Path

a, b = map(lambda f: int(Path(f).read_text()), "ab")
if a + b > 6:
    print("LAB_ASSERT capacity")
    sys.exit(1)
print("test capacity ... ok")
if sys.argv[1] != "screen":
    if min(a, b) < 3:
        print("LAB_ASSERT service_floor")
        sys.exit(1)
    print("test service_floor ... ok")

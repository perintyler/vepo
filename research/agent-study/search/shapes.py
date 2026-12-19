import sys
from pathlib import Path

a, b, c, d, e = [int(Path(k).read_text()) for k in "abcde"]
interaction = a + b > 6 and not e
raise SystemExit(
    int(
        bool(
            {
                "pair": interaction,
                "one": interaction or c,
                "two": interaction or c or d,
                "three": a + b > 6 or c or d or e,
            }[sys.argv[1]]
        )
    )
)

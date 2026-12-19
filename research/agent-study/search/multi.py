from pathlib import Path

a, b, c, d, e = [int(Path(k).read_text()) for k in "abcde"]
raise SystemExit(int((a + b > 6 and not e) or c or d))

from pathlib import Path

try:
    exec(Path(__file__).with_name("multi.py").read_text())
except SystemExit as e:
    print("FAIL" if e.code else "PASS")
    raise

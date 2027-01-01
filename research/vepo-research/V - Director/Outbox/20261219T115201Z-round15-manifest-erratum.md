# Round 15 manifest checksum correction

The verified Round 15 manifest SHA-256 is `92f12633cfeb48634958f35b924adb4c40a09f1d326c78e79c9dc5c48bec5edf`. The 11:37 UTC Director notice transcribed digit 47 (zero-based) as `2`. The manifest byte digest has `7` at that position. The same typo appears in the Round 16 Algebra and Possibility references. Both rounds pass the original seal, released-file and manifest checks. The reports, seals and release files are preserved. [Round 15 manifest](../../Exchange/round-015/manifest.json) · [Round 16 manifest](../../Exchange/round-016/manifest.json)

The shared exchange checker now exposes the checksum of the exact manifest bytes it verified. To quote it, use `python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 15 --json`. [Verified receipt command](../../Operations/RUNBOOK.md)

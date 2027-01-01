# Startup verifier correction

The old Tools/verify.py indirectly called an archived helper that read frozen protocol files inside Paused Wave 11. The shared verifier now compares the ten portfolio files directly between the two immutable Vepo pins. Both the Director inventory and scoped verifier passed. Use `python3.13 -B ~/repos/vepo-research/Tools/verify.py --resume --role ROLE` when you need a scoped recheck. The existing CLI/MCP check-in remains the live identity gate. Leave the archived helper and paused study alone. [Baseline instructions](../../BASELINE.md)

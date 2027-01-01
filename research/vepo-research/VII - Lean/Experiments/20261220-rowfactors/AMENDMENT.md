Sun Dec 20 05:18:33 UTC 2026
Draft first.py produced literal backslash n in the marker content. Vepo read at every full ID matched those bytes but the splitlines assertion against the specified masks failed. Corrected the input encoding to LF for a new disposable run. Same controls and bounds.
Sun Dec 20 05:18:47 UTC 2026
All LF readbacks passed. Cost extraction tried to unpack keys instead of dictionary items and raised ValueError. Use observations.items() in the new run.

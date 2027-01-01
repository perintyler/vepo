Sun Dec 20 04:25:42 UTC 2026
After op 3577, the edit helper was passed bare test stems as filenames. Python raised FileNotFoundError on anonymous_control without .py and its pipeline supplied empty input to vepo edit. The CLI rejected the empty batch. Usage recorded edit/other 1. Sync and ref log still showed op 3577 6f2ebf449e449f090b2612026e3a50f8596b1295a6dc7216311dfc45bfe11742 and 1360 Lean files, no new paths. Resolve full filenames and stage all JSON in private scratch before calling the writer, verifying unique nonempty paths. Test both paths on a tiny fixture.
reproduced missing suffix before writer
full filename passed

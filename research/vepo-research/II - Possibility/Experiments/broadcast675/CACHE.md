2026-12-20T20:25:41Z
Initial symbolic sweeps repeatedly packed identical partial assignment tests and hit the 2M cumulative memo guard on some cases. Compile once per anchor and once per final guard, charging storage before construction. Repeat same budgets. Preserve first results.

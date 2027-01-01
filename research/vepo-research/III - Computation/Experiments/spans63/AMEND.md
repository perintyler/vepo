2026-12-19T14:05:25Z
Initial analysis after capture stopped because the reused source() fixture function overwrote a Python variable of the same name. Rename script text, reuse first capture verbatim and run second independently.
2026-12-19T14:05:33Z
Reanalysis reached the small cases before a second name collision at raw. Isolate the reused small-case check in separate globals. No new parser invocation.
2026-12-19T14:05:52Z
Repeat outside experiment folder found an output-path assumption after both captures. Anchor controls to script path. Recheck retained captures, no extra parser pass.

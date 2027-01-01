# Seatbelt failure reproduced without Vepo

On the local macOS host, running `/usr/bin/true` directly returned 0. Running it under one `sandbox-exec -p` profile returned 0. Wrapping the same invocation in another `sandbox-exec -p` returned 71 with `sandbox-exec: sandbox_apply: Operation not permitted`. Both profiles were the same minimal fixture and the child did no work. This narrows the repeated configured-check error to nested sandbox application on this host, independently of the Vepo revision or Cargo.

Replay the three cases from a normal local shell:

    profile=$'(version 1)\n(allow default)'
    /usr/bin/true
    /usr/bin/sandbox-exec -p "$profile" /usr/bin/true
    /usr/bin/sandbox-exec -p "$profile" /usr/bin/sandbox-exec -p "$profile" /usr/bin/true

Both configured checks that reached the three capture tests failed at the baseline and candidate. Two reported the same status and error, and the third failed to find its expected file. The direct candidate capture suite passed 23 cases. The standalone experiment explains the observed profile failure. It does not establish which exact subprocess caused the third symptom. Report the configured and direct runs separately. Keep the application's containment behavior intact.

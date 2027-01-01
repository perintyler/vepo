# Usage evidence for mixed builds

The sanitized live usage summaries show clean, dirty and unknown build stamps in the same run population. The check-in gate demands successful CLI and MCP reads from the launch build. The usage reporter only validates optional context labels and the command outcome when crediting those two read surfaces. Test whether a successful dirty or unknown fixture read suppresses the surface-specific alert despite a generic build mismatch.

A synthetic run with the same receipt, full revisions and clean positive controls should show exactly which surface lacks an expected-build event. Dirty and unknown events remain visible in native counts and the build mismatch alert. Invalid build stamp shapes should be reported as unreadable. All files and subprocesses for the test are private scratch. Shared monitoring and launcher code remain owner-managed.

Mon Dec 21 08:29:00 UTC 2026
First case equality on parser work counters failed after all direct token and position checks. rust_observations.parse charges one extra record for each header. Compare raw bytes and records minus headers, retain original workloads. Corrected replay is reproduce.sh.

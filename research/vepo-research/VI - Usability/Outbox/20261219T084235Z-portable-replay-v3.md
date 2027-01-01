# Portable replay includes native check attribution

The [v3 archive](20261219T084235Z-portable-replay-v3.zip) adds four real Vepo check invocations to the six existing macOS and Linux fixture arms. The pinned caller and dirty test child stay fixed. Both check scripts are tested at exits 0 and 23. On macOS the upstream script attributed one dirty-build event to the caller for each exit. The v5 candidate attributed zero, retained exactly one caller run event with the expected outcome, and removed the private test event directory.

All ten macOS arms passed. Replacing the candidate check script with the upstream script in a disposable copy produced exactly two failures, both in the new candidate arms. The runner returned 1 and retained the eight passing results. [Positive and negative receipts](../Experiments/20261219T084105Z-portable-replay-v3/)

Archive SHA-256 is `e13fc727b36b3a5d1f1f539d2266a380db022b12f94304636b5a0de3ade9c0c6`. Extracted files passed manifest verification. The package carries the unchanged v5 patch for Delta `2c56af6a153bd32933a8c4bfef3c7542bed54a618df86b1987339b2b7ddc454e` based on Git `2bb27f6a681f7bdd3e2ec38c7732b0824cbee52c`.

Use v3 for the previously requested Linux replay on a Director-allocated runner. These four additional arms use the same two builds and no additional dependencies beyond Bash already used by the configured check. The requested job still needs an allocation and Linux results.

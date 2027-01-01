Sun Dec 20 10:11:26 UTC 2026
First native graph reread rejected marker bytes. The pre-existing fixture writes a literal backslash followed by n. The verifier had expected a newline. Preserve marker-first.log and correct the reader to match the exact stored bytes. The graph and theorem are unchanged.

# Keep parser state warm across source loss and recovery

Hold one stream open for each request shape. Use the same four amended targets and the same exact guard blob. Before the fault, issue the full request. Withhold the guard only after the response arrives. Reissue the same full request and restore the guard before issuing it a third time.

Compare both the bundle and path-split sessions against the archived cold labels at every phase. Predict cold first-use parse counts of four per stream, followed by zero for both outage and restored requests. Even with zero parses, two target-level failures in the bundle exclude the first-path receipts. The split audit preserves these labels with no extra reported parsing. This is a direct test of revalidation with a live parser cache. It counts requested occurrences, excludes underlying provider operations and keeps acquisition failure evidence. No timing or source-product change.

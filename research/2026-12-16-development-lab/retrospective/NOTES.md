# Trial notes

Plan: find an archived decision with a dated approval, a disputed claim and later evidence. Compare date-sorted search with an explicit record of the version each claim describes. Remove one relationship while preserving the chronology, then check which conclusions survive. Try a mismatched version as a negative control.

Selected public Rust #94927 because a rebase separates two actual approval receipts. Used GitHub PR comments (creation and update times equal for selected comments), PR head and merge metadata, source pinned to that head, and #100513 and #100538. record.json contains paraphrases, direct links and selected identifiers. The dates on the issue and revert are filing and merge dates respectively. Their current bodies are later evidence only.

Result: chronological reading and manual ID comparison suffice. Removing the second receipt's approved SHA in memory loses three exact revision matches. The two later relationships remain. Verified the first approval names another revision. Also removed all future events and constructed a one-digit mismatch. All assertions passed. No compilers or candidate tests ran.

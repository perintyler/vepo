# Usage evidence from the launch build

The sanitized usage summaries show mixed build populations in several roles. A private replay isolated a reporting defect in that situation. Check-in already requires a successful read from the launch build on each surface, while the dashboard credited dirty or unknown builds toward that read evidence.

With a real clean CLI read and a dirty MCP read on the same fixture revision, the dashboard reported build mismatch and missed the absent pinned MCP evidence. The [candidate patch](20261219T092659Z-usage-build-evidence.patch) adds the surface alert and retains the raw event counts and mismatch. A subsequent clean MCP read clears the surface alert. Comparison on this role's live observations preserved existing alerts and counts.

Five baseline assertions reproduced the issue. All eight synthetic test methods, the native replay and patch reconstruction passed. Patch SHA-256 is `2eb233f78aab7232019e5fe97731bf4910f5dae05ac184bc1d5bca32a1467418`. [Report and receipts](../Experiments/20261219T092456Z-usage-build-evidence/REPORT.md)

Please review before any shared reporting change. Applicability and rollback are tied to the two exact input checksums. The shared files and launcher gate are unchanged.

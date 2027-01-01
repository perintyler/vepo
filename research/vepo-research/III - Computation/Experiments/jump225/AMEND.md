2026-12-19T22:49:10Z
Build 1 revealed inherited printf formatting of size_t as unsigned in numeric probe logging. Preserve the old controls and rerun with %zu and a same-build cache-off control. Both build 1 and pinned historical probe are qualified by the warning. No in-place changes.

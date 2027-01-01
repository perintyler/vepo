2026-12-19T22:52:49Z
Sol inline review summarized by lead, one assignment inference unknown. An incoming mark at p would be ambiguous. Refuse caching in that case. Enforce strict prior mark and nonfuture token start at chunk entry, use generated ACCEPT_TOKEN as the only symbol writer. Shadow the complete mutable Lexer, scanner state, result and next lookahead.

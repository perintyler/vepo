# Independent evidence audit

Audit time: 2026-12-19 08:05 UTC.

## State identity, diagnostics, and order

Read only `raw.json`; the three requests in each phase retain the delta order **D, A, D**, where D is `d18729fb728e25d52d7ecb5a04902ccc6217a9c22828dc2dd2ed0c70257be9c1` and A is `a19174a830d64e838eab5d6855c78300dd3baa2d191add404163ec3eed3e904a`.

- **before:** all three statuses are `parse_error`. Each report uses `tree-sitter`, has `draft: null`, and lists `a.rs`, `b.rs`, `a.rs` in that order. Both `a.rs` entries retain Rust, digest `5332332257d93341e51d5929398a1ca0f4110234161f58f063ff1bac95b88534`, non-executable, and the line 1 / byte column 1 `unexpected syntax` diagnostic. `b.rs` retains Rust, digest `1523e71dc71739c538a9c46d592722ed9faa3cea0cb1958da67b9c5deaf5f44f`, executable, with no issue. Warm counts are 2 parses and 1 pool; cold parses 2, single parses 6.
- **loss:** all three statuses are `unavailable`, with `tree-sitter` and `draft: null`. Each has the same direct-view missing Git object diagnostic for `8acefcd8965d4e7b3176b8adc28bdfae8a03308f`. Warm, cold, and single parse counts and pool count are all 0.
- **restored:** all three reports return to the same `parse_error`, file order, digests, executable flags, and syntax diagnostics as before, with the same D, A, D delta order. Warm counts are 0 parses and 0 pools; cold parses 2 and single parses 6. Thus the report identities/diagnostics restore while the warm parse count remains zero.
- **absent:** all three statuses are `unavailable`, with `tree-sitter` and `draft: null`, same D, A, D order, and the direct-view `missing file absent.rs` diagnostic for each. Warm, cold, and single parse counts and pool count are all 0.

## Switch-mask parse-count degree

The raw evidence has 16 ordered switch observations. Taking observation index as the four-bit mask (least significant bit first), fresh parse counts are zero at every mask except 7 and 15, where each count is 3. The Boolean multilinear/Möbius expansion has exactly one nonzero coefficient: coefficient 3 on subset mask 7. Therefore the measured count function is `3*x0*x1*x2`, independent of `x3`, and has degree **3**. In particular the weight-3 masks have counts 3 at mask 7 and 0 at masks 11, 13, and 14.

Observations restricted to Hamming radius 2 (masks of weight at most 2) do **not** determine values at weight 3 without an additional degree bound: a degree-3 term can vanish throughout that radius and differ at weight 3. Here the full 16-mask table directly observes those weight-3 values; the radius-2 subset alone does not imply them.

## Replay and effort

Replay/check: loaded and inspected only the specified `raw.json` using small Python 3.13 `-B` invocations; independently enumerated the 16 parse counts and computed their Boolean Möbius coefficients. No Vepo command or experiment was rerun. The raw evidence does not provide an audit effort counter; that count is unavailable.

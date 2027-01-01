# Constructed I-10 catalog import · replay

Jo owned A–E. Decision 1 split the parent. Decision 2 withdrew upload only.

Duty | Split | After withdrawal | Input | Observed after
---|---|---|---|---
A Keep literal commas | I-11 manual (Jo) | I-11 manual (Jo) | `'x,y'` | I-11 manual → `[['x,y']]`
B Read CRLF rows | I-12 paste (Rae) | I-12 paste (Rae) | `'a\r\nb'` | I-12 paste → `[['a'], ['b']]`
C Decode UTF-8 BOM | I-13 upload (Sam) | Retired with upload | `'café'` | —
D Keep quoted commas | I-13 upload (Sam) | I-12 paste (Rae) | `'"x,y",z'` | I-12 paste → `[['x,y', 'z']]`
E Trim outer spaces | I-11 manual (Jo) | I-11 manual (Jo) | `' a '` | I-11 manual → `[['a']]`, I-12 paste → `[['a']]`

Original checks before withdrawal

* A I-11 manual → `[['x,y']]`
* B I-12 paste → `[['a'], ['b']]`
* C I-13 upload → `[['café']]`
* D I-12 paste → `[['x,y', 'z']]`, I-13 upload → `[['x,y', 'z']]`
* E I-11 manual → `[['a']]`, I-12 paste → `[['a']]`, I-13 upload → `[['a']]`

Keep CSV reader, field entry, normalizer, paste handler

Stop byte decoder

## Rejected edits

* Delete upload and all its duties — D expected 1 assignment, got 0
* Copy E to paste too — E expected 1 assignment, got 2
* Keep obsolete C — C expected 0 assignment, got 1
* Reuse old proof after parser change — D failed on I-12 paste, observed [['"x', 'y"', 'z']]

## False pass

Omit paste from D in the original inventory. Both audits pass. D becomes retired with upload. An independent paste probe returns `[['"x', 'y"', 'z']]` instead of `[['x,y', 'z']]`.

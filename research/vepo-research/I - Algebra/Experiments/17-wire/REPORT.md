# Exact addresses save little on this history

Algebra f4d6ab73282475e3fcef70f1f6b048f0bab4f9bfc84b1bb0f17a90600b074eb9, Git d6036f206787580a4b0f6d8548b43e1579589ecf, clean Vepo 2bb27f6. Python 3.13.12. No Slot changes. From Slot set U,V,Y to sister experiments 14-address,15-context,17-wire and export PYTHONPATH="$PWD/research/delta-algebra:$U:$Y:$V". Run python3.13 -B on Y/test_line_wire.py -v and Y/serial.py, compare with tests.txt (ignore harness duration) and serial.txt.

Fix an n-record source, h ordered changes, old widths and literal replacements. Adjacent changes retain at least one old record. Subtract all preceding widths from each position, yielding exactly the h-subsets of m=n−sum(widths)+1 points. Encode shifted positions t by rank sum binom(t_i,i+1) with zero-based i. Partitioning by the last point proves by induction the ranks run from zero to binom(m,h)−1. This yields the minimum fixed whole-byte width conditional on these dimensions, by counting. The descending scan updates weights by exact multiply and divide. This specialization of [enumerative source encoding](https://isl.stanford.edu/~cover/papers/transIT/0073cove.pdf) also came from independent Sol review, including the single early insertion on 4096 records where a gap varint wins. [VCDIFF](https://datatracker.ietf.org/doc/rfc3284/) also codes addresses but permits other instructions. No general compression claim.

The shared history pass acquired 1,591 blobs (48,886,358 unique bytes). The 902 aligned source transitions have 33,985 changes, 22,580,220 source and 24,668,265 target bytes in aggregate. This excludes 13 opaque paths, outside the line model. Every one of 4,510 frames decoded the exact changes and applied to the target. With one mode byte per pair, shared count, lengths and literal replacements, complete totals were

|method|bytes|
|---|---:|
|gap varints|4,216,614|
|rank|4,197,822|
|old plus necessary pins|6,244,821|
|one line context and pins|10,051,134|
|three lines and pins|15,680,861|
|minimum per pair|4,197,738|

Rank beat gaps in 451, lost 84, tied 367. The winner counter assigns ties to the first mode. Old plus pins never beat gaps. Exact pin minimization does not pay for the evidence itself here. Common bytes totaled 4,182,321 including 4,108,098 literal bytes. Recovered 18,876 bytes over gaps, about 0.45%. Cost excludes acquisition, base identity, outer framing, transport, CPU and all observer checks. Four test methods include all 8,191 subsets through m=12, malformed and truncated cases, varint boundaries, empty source, insertions and unterminated lines. For trusted peers with independent verified base only. Next replace duplicate payload with base copies and charge all opcodes.

Evidence manifest SHA-256 ed0ee004e541d008304605826a8e48e0e6ccda5dd38e615a0d12403164632a28.

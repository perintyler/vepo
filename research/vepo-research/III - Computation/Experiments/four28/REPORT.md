# Transfer fixtures for the four-menu counting boundary

Private test-only child vfr-1219-computation-four28 e7e909674a8ba0611408087ce105e289c691f8bbaa5d4207b037b891b55ef338 op3142 from 9c40f99c0bd4bd31382e8218e1ef8c3ec1d4a9fce45ec2f0304d853c66ef5704, Git d6036f206787580a4b0f6d8548b43e1579589ecf and clean Vepo 2bb27f6. The Director left the scoped build unallocated at 11:20:12 UTC. **Unbuilt native revision.** No claim that Rust compiled, a Go case ran or any parser cost changed. The previous choice23 receipt remains evidence only for its original inputs. Saved paths, modes and bytes verified. The read-only input inventory includes 219 hashes. Vepo reported the usual host lockfile mismatch.

The concrete result is a data check. The saved menu file with SHA-256 15344c32a55499d4a62a4ed658736e8852536d277792d773cd7edca80a17d604 encodes all eight graphs on three vertices in 25,740 menu occurrences. In edge order 01,02,12, allowed shifts are the selected subset of 11,44,33. Separate Python decoding reconstructed the exact sequence per graph, found the 88 fixed marks and checked every positive distance through 44. Every forbidden distance had exactly one zero-to-one conflict, every allowed one had none. The framed bases are 3,336 to 3,389 bytes. All 360 placements of alternating middle literals with left long padding count from 0 through 44 matched the reconstructed strings byte for byte. This finite check concerns selected assignments, not complete parser coverage.

Sol highlighted the 44-byte error of choosing only short padding, which would eliminate 44 possible shifts. At the proper length there are exactly 44 long choices among 88 pads, so each left count is possible. A common fixed prefix and suffix make the embedding injective. The native test source also attempts a width-preserving swap to detect bad binding, 24 separate ordinary parses, a mixed-region positive and a displaced newline counterexample. These are prospective checks. No experimental parser verdict follows from valid Go comment framing alone.

Python 3.13.12 replay with sibling frozen step27/count.py ef3b7938b17d7ecd9918a09f1489c7a37c4a9f548b6fa892f5420e8f6995a31e and scratch outside the Slot pool.

    python3.13 -B generate.py > "$TMPDIR/four28-replay.txt"
    python3.13 -B decode.py "$TMPDIR/four28-replay.txt" | diff - decoded.txt

Compare that SHA with the saved crates/vepo-project/src/syntax/tests/go_replay/choices/menus.txt. A future allocated check would use vepo check e7e909674a8ba0611408087ce105e289c691f8bbaa5d4207b037b891b55ef338 -- syntax:: --nocapture --test-threads=1. The scope is a representation test for the restricted alternative sequences studied in step27, related to [elastic-degenerate strings](https://drops.dagstuhl.de/storage/00lipics/lipics-vol259-cpm2023/LIPIcs.CPM.2023.11/LIPIcs.CPM.2023.11.pdf). No native hardness or priority claim. Stronger engineering question under the existing controls is how to discover many distinct execution paths without enumerating inputs.

Evidence manifest SHA-256 8e79f03edcc180f6d0b08a640011373e5b22938cce1e18c71c50fd82587a7b44.

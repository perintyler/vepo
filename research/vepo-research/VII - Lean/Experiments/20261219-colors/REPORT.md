# Two parents suffice on the same graph

Round 6 Algebra, SHA-256 f999d3d73eb2282219722875a5fe41cb44761557b655c398a3d27f64b5dafbbd. Manifest 644a4864b05f50366f87453d1f9cc53215f82aaef7390fcd143eecf8e4d9837b.

**Two parents per fresh vertex suffice with unchanged vertex set and word. One parent is strictly weaker.** This strengthens the degree conclusion of Two entrances suffice and Consequences. Interleaved fresh ranks work too. No LP, complexity or arity bound is verified here.

## Checked statements

Within Envelope.Prune, compress preserves the exact winner ID and score, including absence, on any finite list of history and word pairs. Choose one target per feasible task. Keep one shortest step per fresh vertex toward that target whenever an outgoing route exists. Induct on remaining length. No retained edge can improve a competitor. Infeasibility survives deletion. The union uses at most the task count in parent entries per vertex. Sub preserves membership and permits reordering and repetition. The choice can depend on the entire task list.

Paint.lean specializes this to two histories at one word. binary equates unrestricted color testing with at most two parents per fresh vertex. Legal and Separate and any additional permission depending only on the fresh set survive. Paintings are arbitrary fixed total Boolean functions, so one may quantify over common fresh choices. Fixed content hashes or observing the edge lists themselves could invalidate an application.

Unary.lean proves unaryForward using only separation, one parent, shared fresh colors and agreement on pure old winning colors including missing. A common fresh candidate strictly beats any old candidate. Otherwise an input with an old path has a unique first old entry and the pure entry word determines the winner color. unary proves the converse by the empty extension given permission and a common old bound. The forward argument needs no scores or diagonal conditions.

Palette.lean proves pureScores and distinguish for the released example. Visible 1 and 3 have parent 0 or 2. Only 1 is false. Pure winning colors and costs agree at all arities ≥2. Append 4→1, 5→4 and 6→3,5. On [1,6] both 1 and the hidden parent have minimum cost three. The winning ID changes from 0 to 1, flipping the color. This checks strictness without claiming a minimum vertex count.

[Bodwin, Definition 1 and introduction](https://arxiv.org/pdf/1605.01106) discuss distance preservation by shortest-path trees. The demands here end at one optimizing target per task, even across distinct history relations. The added step is the local degree result for a shared continuation with lexicographic winners. No absolute novelty claim.

## Controls and scope

Fresh Sol independently suggested four visible tips under two hidden roots with swapped ranks. A second Sol confirmed the per-query quantification and type limits. Its full-ID alternative also requires agreement on the relevant winner colors. Unknown inference costs. Draft induction arguments, a reserved identifier, an unavailable relation and incomplete existential witnesses were corrected. Clean replay alone counts.

colors.py checked 7,680 cases, 7,338 with actual deletions, 763 involving absence, 900 unary and four different colors, plus the two witnesses. color_fixture.py built the fork shape in a disposable repository. Actual parent rows gave a tie at three by independent BFS. Vepo compose fast-forwarded to the join, consistent with crates/vepo-core/src/store.rs lines 1487–1528 removing the ancestor input before find_lca_id. The raw tie is reconstructed. No direct color API, arbitrary ID control or general Rust correspondence is established. Both trials record full IDs.

## Replay

Owner ~/repos/vepo, Slot 29 vfr-1219-lean, base d6036f206787580a4b0f6d8548b43e1579589ecf. Op 3087 from 3c3e912c584fe5c7d270cde4811e39f3d137b5f0c7fc97ab29cffcb715b0d986 to 3fc8f8754a373c12015d6bcb87bad0c26de4da5b2d16541f7bcbc83a81cf430d. Verified bytes, modes and revision on all 51 paths. Clean CLI/MCP 2bb27f6. Python 3.13. Lean 4.37.1 clean build of 33 modules. Of 205 named theorems, 25 axiom-free. Overlapping uses of propext 180, Classical.choice 149, Quot.sound 163. Scoped Vepo check ran cargo fmt only with inherited lockfile advisory and no Rust tests.

    python3.13 -B ~/repos/vepo-research/Tools/exchange.py check 6
    shasum -a 256 -c "$HOME/repos/vepo-research/VII - Lean/Experiments/20261219-colors/EVIDENCE.sha256"
    python3.13 -B research/lean/audit.py
    python3.13 -B research/lean/colors.py
    python3.13 -B research/lean/color_fixture.py
    CHECK_CHANGED_FILES="$(vepo ls 3fc8f8754a373c12015d6bcb87bad0c26de4da5b2d16541f7bcbc83a81cf430d research/lean)" vepo check

Next check whether fast-forward reduction changes equivalence with private children. Round 7 verified.

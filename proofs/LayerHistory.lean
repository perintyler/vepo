import LayerBook
namespace Envelope
namespace WalkLayers
open AuditWalk
variable {es gs lo hi : Edges} {ids w : Word} {x y z n m k c : Nat} {ds : Sheet}

open Duel

def compare (es gs : Edges) (ids : Word) :=
  let f := book es ids
  let g := book gs ids
  diagnose (table f) (table g) ids (targets ids f) (targets ids g)

theorem tested : decideHistory ids es gs (book es ids) (book gs ids)=some (compare es gs ids) := by
  simp [decideHistory,auditLaw.mpr audited,compare]

theorem equivalent : compare es gs ids=none ↔
    Substitutable (visible ids) (expose ids es) (expose ids gs) := by
  have t := same (ids:=ids) (es:=es) (gs:=gs) (f:=book es ids) (g:=book gs ids)
  rwa [tested,Option.some.injEq,and_iff_right audited,and_iff_right audited] at t

theorem negative {r : Counter} (e : compare es gs ids=some r) :
    Correct (visible ids) (cut ids (book es ids) (book gs ids)) (expose ids es) (expose ids gs) r :=
  (witness (tested.trans (congrArg some e))).2.2

theorem unchanged {f g : Book} (v : Checked es ids f) (u : Checked gs ids g) :
    compare es gs ids=none ↔ decideHistory ids es gs f g=some none := by
  rw [equivalent,same,and_iff_right v,and_iff_right u]

#print axioms equivalent
#print axioms negative
#print axioms unchanged
end WalkLayers
end Envelope

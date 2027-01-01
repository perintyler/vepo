import BatchUnion
namespace Envelope
namespace Batch
open Counts Guarded Winners
variable {w s xs ys : Word} {cs : Rules} {c : Clause} {p : Rule Nat} {k m : Nat}

structure Task where
  cols : Word
  rows : Rules

def Feasible (t : Task) := ∃ w : Word, w ⊆ t.cols ∧ Admits t.rows w

def encodeTask (t : Task) :=
  one t.cols (t.rows.map (charge (price t.cols t.rows)))

def compile : List Task → Box
  | [] => ⟨[], fun _ => false, []⟩
  | t::ts => join (encodeTask t) (compile ts)

theorem realizes (t : Task) : Good (encodeTask t) ↔ Feasible t :=
  oneLaw.trans eliminate

theorem union (ts : List Task) :
    Good (compile ts) ↔ ∃ t ∈ ts, Feasible t := by
  induction ts with
  | nil => simp [compile,Good]
  | cons t ts ih =>
    rw [compile,disjoin,realizes,ih]
    simp

theorem single {q : Query} (h : Correct q) (ts : List Task) :
    ask q (compile ts) = true ↔ ∃ t ∈ ts, Feasible t :=
  (askLaw h _).trans (union ts)

theorem dimensions (ts : List Task) :
    (compile ts).cols.length = (ts.map (fun t => t.cols.length+1)).sum ∧
    (compile ts).rows.length = (ts.map (fun t => t.rows.length)).sum := by
  induction ts with
  | nil => simp [compile]
  | cons t ts ih => simp [compile,join,encodeTask,one,ih.1,ih.2];omega

#print axioms single
#print axioms dimensions
end Batch
end Envelope

import BatchBox
namespace Envelope
namespace Batch
open Counts Guarded Winners
variable {w s xs ys : Word} {cs : Rules} {c : Clause} {p : Rule Nat} {k m : Nat}

def left (x : Nat) := 2*x
def right (x : Nat) := 2*x+1
def pickL (x : Nat) := decide (x%2=0)
def part (d : Bool) (w : Word) := (w.filter (fun x => pickL x == d)).map (·/2)
def pad (d : Bool) (f : Nat → Int) (x : Nat) :=
  if pickL x = d then f (x/2) else 0

def join (a b : Box) : Box :=
  ⟨a.cols.map left ++ b.cols.map right,
   fun x => if pickL x then a.marked (x/2) else b.marked (x/2),
   a.rows.map (pad true) ++ b.rows.map (pad false)⟩

theorem padSum (d) (f : Nat → Int) :
    (w.map (pad d f)).sum = ((part d w).map f).sum := by
  induction w with
  | nil => simp [part]
  | cons x w ih =>
    rw [List.map_cons,List.sum_cons,ih]
    by_cases e : pickL x = d <;> simp [pad,part,e]

theorem halves (a b : Box) :
    w ⊆ (join a b).cols ↔ part true w ⊆ a.cols ∧ part false w ⊆ b.cols := by
  have e (x : Nat) : x ∈ (join a b).cols ↔
      (pickL x = true → x/2 ∈ a.cols) ∧ (pickL x = false → x/2 ∈ b.cols) := by
    simp only [join,List.mem_append,List.mem_map,left,right,pickL,
      decide_eq_true_eq,decide_eq_false_iff_not]
    constructor
    · rintro (⟨y,h,rfl⟩|⟨y,h,rfl⟩) <;> constructor <;> intro t <;>
        first | omega | (rw [show (2*y)/2=y by omega];exact h) | (rw [show (2*y+1)/2=y by omega];exact h)
    rintro ⟨l,r⟩
    by_cases z : x%2=0
    · exact .inl ⟨_,l z,by omega⟩
    exact .inr ⟨_,r z,by omega⟩
  simp [List.subset_def,e,part,forall_and]
  grind

theorem accepts (a b : Box) :
    Accepts (join a b) w ↔ Accepts a (part true w) ∧ Accepts b (part false w) := by
  simp only [Accepts,halves]
  simp only [join,List.mem_append,or_imp,forall_and,List.forall_mem_map,padSum]
  grind

theorem marks (a b : Box) :
    (∃ x ∈ w, (join a b).marked x = true) ↔
    (∃ x ∈ part true w, a.marked x = true) ∨ (∃ x ∈ part false w, b.marked x = true) := by
  simp [join,part]
  grind

theorem splitL (v : Word) :
    part true (v.map left) = v ∧ part false (v.map left) = [] := by
  induction v with
  | nil => simp [part]
  | cons x v ih =>
    simp only [List.map_cons]
    unfold part at *
    simp [left,pickL] at *
    exact ih

theorem splitR (v : Word) :
    part false (v.map right) = v ∧ part true (v.map right) = [] := by
  induction v with
  | nil => simp [part]
  | cons x v ih =>
    simp only [List.map_cons]
    unfold part at *
    simp [right,pickL,show (2*x+1)%2=1 by omega,
      show (2*x+1)/2=x by omega] at *
    exact ih

theorem disjoin (a b : Box) : Good (join a b) ↔ Good a ∨ Good b := by
  have nil (c : Box) : Accepts c [] := by simp [Accepts]
  unfold Good
  simp only [accepts,marks]
  constructor
  · rintro ⟨w,⟨t,g⟩,h|h⟩
    · exact .inl ⟨_,t,h⟩
    exact .inr ⟨_,g,h⟩
  rintro (⟨v,t,h⟩|⟨v,t,h⟩)
  · refine ⟨v.map left,?_⟩
    rw [(splitL v).1,(splitL v).2]
    exact ⟨⟨t,nil b⟩,.inl h⟩
  refine ⟨v.map right,?_⟩
  rw [(splitR v).1,(splitR v).2]
  exact ⟨⟨nil a,t⟩,.inr h⟩

#print axioms disjoin
end Batch
end Envelope

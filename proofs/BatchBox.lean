import BatchCharge
namespace Envelope
namespace Batch
open Counts Guarded Winners
variable {w s xs ys : Word} {cs : Rules} {c : Clause} {p : Rule Nat} {k m : Nat}

structure Box where
  cols : Word
  marked : Nat → Bool
  rows : List (Nat → Int)

def Accepts (b : Box) (w : Word) :=
  w ⊆ b.cols ∧ ∀ f ∈ b.rows, 0 ≤ (w.map f).sum

def Good (b : Box) :=
  ∃ w, Accepts b w ∧ ∃ x ∈ w, b.marked x = true

def scaled (p : Rule Nat) : Nat → Int
  | 0 => -(p.demand:Int)
  | x+1 => p.coeff x

def one (s : Word) (ps : System Nat) : Box :=
  ⟨0 :: s.map Nat.succ,(· == 0),ps.map scaled⟩

def decode : Nat → Option Nat
  | 0 => none
  | x+1 => some x

theorem scaledSum :
    (w.map (scaled p)).sum =
    ((w.filterMap decode).map p.coeff).sum - (w.count 0:Int)*p.demand := by
  induction w with
  | nil => simp
  | cons x w ih =>
    rw [List.map_cons,List.sum_cons,ih]
    cases x with
    | zero => simp [scaled,List.filterMap_cons,decode,Int.add_mul];omega
    | succ x => simp [scaled,decode];omega

theorem oneLaw {ps : System Nat} :
    Good (one s ps) ↔ ∃ w : Word, w ⊆ s ∧ All w ps := by
  constructor
  · rintro ⟨w,⟨e,t⟩,x,m,f⟩
    have z : x=0 := by simpa [one] using f
    subst x
    refine ⟨w.filterMap decode,?_,?_⟩
    · intro x r
      obtain ⟨y,h,g⟩ := List.mem_filterMap.mp r
      have := e h
      cases y <;> simp [one,decode] at *
      grind
    intro p h
    have y := t (scaled p) (List.mem_map.mpr ⟨p,h,rfl⟩)
    rw [scaledSum] at y
    have := Nat.le_mul_of_pos_left p.demand (List.count_pos_iff.mpr m)
    unfold Meets
    rw [← Int.natCast_mul] at y
    omega
  rintro ⟨v,e,t⟩
  refine ⟨0 :: v.map Nat.succ,⟨List.cons_subset_cons _ (List.map_subset _ e),?_⟩,
    0,by simp,rfl⟩
  intro f h
  obtain ⟨p,g,rfl⟩ := List.mem_map.mp h
  have y := t p g
  unfold Meets at y
  rw [List.map_cons,List.sum_cons,List.map_map]
  change 0 ≤ -(p.demand:Int) + (v.map p.coeff).sum
  omega

def ask (q : Query) (b : Box) :=
  q b.cols (Winners.hit b.marked :: b.rows.map fun f => ⟨f,0⟩)

theorem askLaw {q : Query} (h : Correct q) (b : Box) : ask q b = true ↔ Good b := by
  rw [ask,queryWord h]
  have r (w : Word) : Meets w (Winners.hit b.marked) ↔ ∃ x ∈ w, b.marked x = true :=
    (payment b.marked).2
  simp only [Good,Accepts,All,List.mem_cons,or_imp,forall_and,forall_eq,r,
    List.forall_mem_map]
  simp [Meets,and_comm,and_left_comm]

#print axioms oneLaw
#print axioms askLaw
end Batch
end Envelope

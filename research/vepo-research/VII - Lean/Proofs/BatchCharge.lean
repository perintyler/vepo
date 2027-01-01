import BatchSize
namespace Envelope
namespace Batch
open Counts Guarded Winners
variable {w s xs ys : Word} {cs : Rules} {c : Clause} {p : Rule Nat} {k m : Nat}

def price (s : Word) (cs : Rules) :=
  size s cs * (Exterior.Packing.cap s.length (size s cs) + 1)

def charge (m : Nat) (c : Clause) : Rule Nat :=
  ⟨fun x => c.rule.coeff x + m * (Winners.hit c.guard).coeff x, c.rule.demand⟩

theorem value :
    (w.map (charge m c).coeff).sum =
    (w.map c.rule.coeff).sum + m * (w.map (Winners.hit c.guard).coeff).sum := by
  induction w with
  | nil => simp
  | cons x w ih =>
    rw [List.map_cons,List.sum_cons,ih,List.map_cons,List.sum_cons,List.map_cons,
      List.sum_cons,Int.mul_add]
    simp only [charge]
    omega

theorem payment (f : Nat → Bool) :
    (0 ≤ (w.map (Winners.hit f).coeff).sum) ∧
    (1 ≤ (w.map (Winners.hit f).coeff).sum ↔ ∃ x ∈ w, f x = true) := by
  induction w with
  | nil => simp
  | cons x w ih =>
    by_cases t : f x = true
    · rw [List.map_cons,List.sum_cons,show (Winners.hit f).coeff x = 1 by simp [Winners.hit,t]]
      exact ⟨by omega,fun _ => ⟨x,by simp,t⟩,fun _ => by omega⟩
    simp [show (Winners.hit f).coeff x = 0 by simp [Winners.hit,t],t,ih.1,ih.2]

theorem conservative (a : All w (cs.map (charge m))) : Admits cs w := by
  intro c h
  have t := a _ (List.mem_map.mpr ⟨c,h,rfl⟩)
  unfold Meets at *
  rw [value] at t
  by_cases g : ∃ x ∈ w, c.guard x = true
  · exact .inl g
  obtain ⟨l,e⟩ := payment (w:=w) c.guard
  have := mt e.mp g
  rw [show (w.map (Winners.hit c.guard).coeff).sum = 0 by omega,Int.mul_zero,Int.add_zero] at t
  exact .inr t

theorem loss (a : Short.Small s k p) (e : w ⊆ s) :
    -((k*w.length : Nat) : Int) ≤ (w.map p.coeff).sum := by
  induction w with
  | nil => simp
  | cons x w ih =>
    obtain ⟨m,h⟩ := List.cons_subset.mp e
    have := ih h
    have := a.2 x m
    rw [List.length_cons,Nat.mul_succ,Int.natCast_add,List.map_cons,List.sum_cons]
    omega

theorem sufficient (e : w ⊆ s) (a : Admits cs w)
    (b : w.length ≤ Exterior.Packing.cap s.length (size s cs)) :
    All w (cs.map (charge (price s cs))) := by
  intro p t
  obtain ⟨c,h,rfl⟩ := List.mem_map.mp t
  unfold Meets
  rw [value]
  change (c.rule.demand : Int) ≤ _
  obtain ⟨l,r⟩ := payment (w:=w) c.guard
  rcases a c h with g|g
  · have z := bound (s:=s) h
    have := loss z e
    have y := Int.mul_le_mul_of_nonneg_left (r.mpr g) (Int.natCast_nonneg (price s cs))
    have f : size s cs * w.length + size s cs ≤ price s cs := by
      rw [price,Nat.mul_succ]
      exact Nat.add_le_add_right (Nat.mul_le_mul_left _ b) _
    rw [Int.mul_one] at y
    have := z.1
    omega
  have := Int.mul_nonneg (Int.natCast_nonneg (price s cs)) l
  unfold Meets at g
  omega

theorem eliminate :
    (∃ w : Word, w ⊆ s ∧ All w (cs.map (charge (price s cs)))) ↔
    ∃ w : Word, w ⊆ s ∧ Admits cs w := by
  constructor
  · rintro ⟨w,e,a⟩
    exact ⟨w,e,conservative a⟩
  rintro ⟨w,e,a⟩
  obtain ⟨v,t,g,b⟩ := short e a
  exact ⟨v,t,sufficient t g b⟩

#print axioms eliminate
end Batch
end Envelope

import HistogramMaximum
namespace Envelope
namespace Histogram
open Classes FixedLoss
variable {α : Type} [DecidableEq α] {F : Nat → α} {xs : Word} {ys : List α}
  {i j n : Nat}

def peak (zs : List α) : Nat := ((unique zs).map (fun y => zs.count y)).max?.getD 0

theorem frequent (zs : List α) (x : α) :
    ∃ y, zs.count y = peak zs ∧ ∀ z, zs.count z ≤ peak zs := by
  unfold peak
  cases h : ((unique zs).map (fun y => zs.count y)).max? with
  | none =>
    have a := List.max?_eq_none_iff.mp h
    have b (z : α) : z ∉ zs := by
      intro u
      have v : unique zs = [] := by simpa using a
      have := keys.mpr u
      simp [v] at this
    exact ⟨x,List.count_eq_zero_of_not_mem (b x),fun z => by
      rw [List.count_eq_zero_of_not_mem (b z)];omega⟩
  | some n =>
    obtain ⟨p,q⟩ := List.max?_eq_some_iff.mp h
    obtain ⟨y,_,e⟩ := List.mem_map.mp p
    refine ⟨y,e,fun z => ?_⟩
    by_cases t : z ∈ zs
    · exact q _ (List.mem_map_of_mem (f:=fun y => zs.count y) (keys.mpr t))
    rw [List.count_eq_zero_of_not_mem t]
    exact Nat.zero_le _

theorem size (xs : Word) (F : Nat → α) (y : α) :
    (others xs F y).length + (xs.map F).count y = xs.length := by
  unfold others
  induction xs with
  | nil => simp
  | cons i xs ih =>
    rw [List.filter_cons,List.map_cons,List.count_cons,List.length_cons]
    simp only [beq_iff_eq,decide_eq_true_eq]
    split <;> simp_all <;> omega

theorem price (xs : Word) (F : Nat → α) (k : Nat) (d : xs.Nodup) :
    Budget xs F k ↔ min (need (xs.length-peak (xs.map F)) 2)
      (packed xs.length (pairs (xs.map F) (unique (xs.map F)))) ≤ k := by
  obtain ⟨y,e,b⟩ := frequent (xs.map F) (F 0)
  have u := size xs F y
  have v (z : α) : need (others xs F y).length 2 ≤ need (others xs F z).length 2 := by
    have := b z
    have := size xs F z
    unfold need
    split <;> split <;> omega
  rw [minimize d (maximum F d) v,show (others xs F y).length=xs.length-peak (xs.map F) by omega]

#print axioms price
end Histogram
end Envelope

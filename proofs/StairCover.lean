import StairPair
namespace Staircase
variable {X Y : Type} {xs : List X} {ys : List Y} {a : X → Nat} {b : Y → Nat}
variable {x : X} {y : Y} {k j d : Nat}

theorem countSub {f : X → Bool} {us : List X}
    (d : us.Nodup) (h : us ⊆ xs) : us.countP f ≤ xs.countP f := by
  rw [List.countP_eq_length_filter,List.countP_eq_length_filter]
  apply List.Nodup.length_le_of_subset (d.filter _)
  intro x m
  obtain ⟨v,w⟩ := List.mem_filter.mp m
  exact List.mem_filter.mpr ⟨h v,w⟩

theorem covers {ps : List (X × Y)} (h : matching a b xs ys d ps) :
    fits a b xs ys d ps.length := by
  intro j _
  have l : ps.map Prod.fst ⊆ xs := by
    intro x m
    obtain ⟨p,n,rfl⟩ := List.mem_map.mp m
    exact (h.2.2 p n).1
  have r : ps.map Prod.snd ⊆ ys := by
    intro y m
    obtain ⟨p,n,rfl⟩ := List.mem_map.mp m
    exact (h.2.2 p n).2.1
  refine Nat.le_trans ?_ (Nat.add_le_add (countSub h.1 l) (countSub h.2.1 r))
  rw [List.countP_map,List.countP_map]
  clear l r
  induction ps with
  | nil => simp
  | cons z ps ih =>
    have p := (h.2.2 z (by simp)).2.2
    have v := ih ⟨(List.nodup_cons.mp h.1).2,(List.nodup_cons.mp h.2.1).2,
      fun i m => h.2.2 i (by simp [m])⟩
    rw [List.length_cons,List.countP_cons,List.countP_cons]
    simp only [Function.comp_apply,decide_eq_true_eq]
    split <;> split <;> omega

theorem threshold (u : xs.Nodup) (v : ys.Nodup) :
    (∃ ps, matching a b xs ys d ps ∧ ps.length=k) ↔ fits a b xs ys d k :=
  ⟨fun ⟨_,h,g⟩ => g ▸ covers h,pairUp u v⟩

def minThrough (f : Nat → Nat) : Nat → Nat
  | 0 => f 0
  | n+1 => min (minThrough f n) (f (n+1))

theorem through (f : Nat → Nat) (n k : Nat) :
    k≤minThrough f n ↔ ∀ j, j≤n → k≤f j := by
  induction n with
  | zero => simp [minThrough]
  | succ n ih =>
    rw [minThrough,Nat.le_min,ih]
    constructor
    · rintro ⟨h,g⟩ j p
      by_cases q : j≤n
      · exact h _ q
      rw [show j=n+1 by omega]
      exact g
    exact fun h => ⟨fun j m => h j (by omega),h _ (Nat.le_refl _)⟩

def price (a : X → Nat) (b : Y → Nat) (xs : List X) (ys : List Y) (d : Nat) :=
  minThrough (fun j => rows a xs j + cols b ys d j) (d+1)

theorem priceLaw : k≤price a b xs ys d ↔ fits a b xs ys d k :=
  through _ _ _

#print axioms threshold
#print axioms priceLaw
end Staircase

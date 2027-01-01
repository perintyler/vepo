import DualWeights
namespace Counts
namespace Dual
variable {α : Type} {x : α} {xs : List α} {ps : System α} {p q : Rule α} {ys zs : List Nat}

theorem mono {f g : α → Int} (a : ∀ x ∈ xs, f x ≤ g x) :
    dot f xs ys ≤ dot g xs ys := by
  induction xs generalizing ys with
  | nil => exact Int.le_refl _
  | cons x xs ih =>
    cases ys with
    | nil => exact Int.le_refl _
    | cons y ys =>
      rw [dot,dot]
      exact Int.add_le_add (Int.mul_le_mul_of_nonneg_right (a x (by simp)) (Int.natCast_nonneg y))
        (ih (fun _ m => a _ (List.mem_cons_of_mem _ m)))

theorem zero (xs : List α) (ys) : dot (fun _ => 0) xs ys = 0 := by
  induction xs generalizing ys with
  | nil => rfl
  | cons x xs ih => cases ys <;> simp [dot,ih]

theorem step (x : α) (y : Nat) :
    dot (fun p : Rule α => dot p.coeff (x::xs) (y::zs)) ps ys =
    dot (fun p => dot p.coeff xs zs) ps ys - dot (column x) ps ys * y := by
  induction ps generalizing ys with
  | nil => simp [dot]
  | cons p ps ih =>
    cases ys with
    | nil => simp [dot]
    | cons t ts =>
      rw [dot,ih,dot,dot,dot]
      unfold column
      grind

theorem weak (a : ∀ x ∈ xs, 0 ≤ dot (column x) ps ys) :
    dot (fun p : Rule α => dot p.coeff xs zs) ps ys ≤ 0 := by
  induction xs generalizing zs with
  | nil => simp [dot,zero]
  | cons x xs ih =>
    cases zs with
    | nil => simp [dot,zero]
    | cons z zs =>
      rw [step]
      have := ih (zs:=zs) (fun _ m => a _ (List.mem_cons_of_mem _ m))
      have := Int.mul_nonneg (a x (by simp)) (Int.natCast_nonneg z)
      omega

theorem excludes (a : Solves ps ys (dual xs)) (b : Solves xs zs ps) : False := by
  obtain ⟨h,g⟩ := shape.mp a
  have y : dot rhs ps ys ≤ dot (fun p => dot p.coeff xs zs) ps ys := mono b
  have := weak (zs:=zs) g
  omega

theorem farkas :
    (∃ ys, Solves ps ys (dual xs)) ↔ ¬∃ zs, Solves xs zs ps := by
  constructor
  · rintro ⟨ys,h⟩ ⟨zs,g⟩
    exact excludes h g
  exact fun h => witness (reject.mpr (fun zs b => h ⟨zs,b⟩))

#print axioms farkas
end Dual
end Counts

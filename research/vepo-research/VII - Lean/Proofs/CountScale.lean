import CountProject
namespace Counts
variable {α : Type} {x : α} {xs : List α} {ys : List Nat}
variable {ps : System α} {p q : Rule α} {y d : Nat}

def factor (x : α) : System α → Nat
  | [] => 1
  | p::ps => max 1 (p.coeff x).toNat * factor x ps

theorem positive (x : α) (ps : System α) : 0 < factor x ps := by
  induction ps with
  | nil => simp [factor]
  | cons _ _ ih => rw [factor];exact Nat.mul_pos (by omega) ih

theorem divides (m : p ∈ ps) (a : 0 < p.coeff x) :
    (p.coeff x).toNat ∣ factor x ps := by
  induction ps with
  | nil => simp at m
  | cons q qs ih =>
    rw [factor]
    rcases List.mem_cons.mp m with rfl|n
    · rw [Nat.max_eq_right (show 1 ≤ (p.coeff x).toNat by omega)]
      exact Nat.dvd_mul_right _ _
    exact Nat.dvd_mul_left_of_dvd (ih n) _

def offer (x : α) (xs : List α) (ys : List Nat) (d : Nat) (p : Rule α) :=
  (d / (p.coeff x).toNat) * (deficit xs ys p).toNat

def largest (x : α) (xs : List α) (ys : List Nat) (ps : System α) :=
  (0 :: ps.map (offer x xs ys (factor x ps))).max (by simp)

theorem pays (m : p ∈ ps) (a : 0 < p.coeff x) (r : 0 ≤ deficit xs ys p) :
    p.coeff x * (offer x xs ys (factor x ps) p : Int) =
      (factor x ps : Int) * deficit xs ys p := by
  have e := congrArg (fun n : Nat => (n : Int)) (Nat.mul_div_cancel' (divides m a))
  simp only [Int.natCast_mul,Int.toNat_of_nonneg (show 0 ≤ p.coeff x by omega)] at e
  unfold offer
  rw [Int.natCast_mul,Int.toNat_of_nonneg r,← Int.mul_assoc,e]

theorem above (m : p ∈ ps) (a : 0 < p.coeff x) :
    (factor x ps : Int) * deficit xs ys p ≤
      p.coeff x * (largest x xs ys ps : Int) := by
  by_cases r : 0 ≤ deficit xs ys p
  · rw [← pays m a r]
    apply Int.mul_le_mul_of_nonneg_left _ (by omega)
    exact Int.ofNat_le.mpr (List.le_max_of_mem (List.mem_cons_of_mem _
      (List.mem_map.mpr ⟨p,m,rfl⟩)))
  have t := Int.mul_le_mul_of_nonneg_left (show deficit xs ys p ≤ 0 by omega)
    (show 0 ≤ (factor x ps : Int) by omega)
  have := Int.mul_nonneg (show 0 ≤ p.coeff x by omega)
    (show 0 ≤ (largest x xs ys ps : Int) by omega)
  omega

#print axioms above
end Counts

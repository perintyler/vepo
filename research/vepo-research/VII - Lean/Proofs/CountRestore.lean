import CountScale
namespace Counts
variable {α : Type} {x : α} {xs : List α} {ys : List Nat}
variable {ps : System α} {p q : Rule α} {y d : Nat}

theorem below (t : Bounds x xs ys ps) (n : q ∈ ps) (b : q.coeff x ≤ 0) :
    (factor x ps : Int) * deficit xs ys q ≤
      q.coeff x * (largest x xs ys ps : Int) := by
  have non := Int.mul_le_mul_of_nonneg_left (t.1 q n b)
    (show 0 ≤ (factor x ps : Int) by omega)
  by_cases zero : largest x xs ys ps = 0
  · simp [zero];omega
  by_cases neg : q.coeff x < 0
  · have pos : largest x xs ys ps ∈ 0 :: ps.map (offer x xs ys (factor x ps)) :=
      List.max_mem (by simp)
    obtain ⟨p,m,e⟩ := List.mem_map.mp ((List.mem_cons.mp pos).resolve_left zero)
    have a : 0 < p.coeff x := by
      by_cases h : p.coeff x ≤ 0
      · simp [offer,show (p.coeff x).toNat=0 by omega] at e
        omega
      omega
    have r : 0 ≤ deficit xs ys p := by
      by_cases h : deficit xs ys p ≤ 0
      · simp [offer,show (deficit xs ys p).toNat=0 by omega] at e
        omega
      omega
    have k := pays m a r
    rw [e] at k
    have u := Int.mul_le_mul_of_nonneg_left (t.2 p m a q n neg)
      (show 0 ≤ (factor x ps : Int) by omega)
    apply Int.le_of_mul_le_mul_left _ a
    have v := congrArg (fun z => q.coeff x * z) k
    grind
  rw [show q.coeff x=0 by omega,Int.zero_mul]
  omega

def restore (x : α) (xs : List α) (ps : System α) (ys : List Nat) :=
  largest x xs ys ps :: scale (factor x ps) ys

theorem raise (t : Solves xs ys (project x ps)) :
    Solves (x::xs) (restore x xs ps ys) ps := by
  intro p m
  apply (headLaw ..).mpr
  have h : (factor x ps : Int) * deficit xs ys p ≤ p.coeff x * (largest x xs ys ps : Int) :=
    if a : 0 < p.coeff x then above m a else below (projected.mp t) m (by omega)
  have r := Int.mul_le_mul_of_nonneg_right
    (show (1:Int) ≤ (factor x ps : Int) by have := positive x ps;omega)
    (show (0:Int) ≤ p.demand by omega)
  unfold deficit at *
  rw [scaled]
  rw [Int.mul_sub] at h
  omega

#print axioms raise
end Counts

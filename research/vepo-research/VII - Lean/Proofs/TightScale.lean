import CountCases
namespace Counts
namespace Short
variable {α : Type} {x : α} {xs : List α} {ys : List Nat} {ps : System α}
  {p q : Rule α} {y d k : Nat}

def Lifts (x : α) (xs : List α) (ys : List Nat) (ps : System α) (d y : Nat) :=
  ∀ q ∈ ps, (d : Int)*deficit xs ys q ≤ q.coeff x * y

theorem large (t : Solves xs ys (project x ps)) :
    Lifts x xs ys ps (factor x ps) (largest x xs ys ps) := by
  intro q n
  by_cases h : 0 < q.coeff x
  · exact above n h
  exact below (projected.mp t) n (by omega)

theorem shrink (t : Solves xs ys (project x ps))
    (e : (d : Int) * largest x xs ys ps = (factor x ps : Int)*y) :
    Lifts x xs ys ps d y := by
  intro q n
  have m := Int.mul_le_mul_of_nonneg_left (large t q n) (show 0 ≤ (d : Int) by omega)
  have a := congrArg (fun z => q.coeff x * z) e
  apply Int.le_of_mul_le_mul_left _ (show 0 < (factor x ps : Int) by have := positive x ps;omega)
  grind

theorem restoreSmall (dpos : 0 < d) (t : Lifts x xs ys ps d y) :
    Solves (x::xs) (y::scale d ys) ps := by
  intro p m
  have h := t p m
  apply (headLaw ..).mpr
  have r := Int.mul_le_mul_of_nonneg_right
    (show (1:Int) ≤ d by omega) (show (0:Int) ≤ p.demand by omega)
  unfold deficit at *
  rw [scaled]
  rw [Int.mul_sub] at h
  omega

theorem tight (z : largest x xs ys ps ≠ 0) :
    ∃ p ∈ ps, 0 < p.coeff x ∧ 0 ≤ deficit xs ys p ∧
      p.coeff x * (largest x xs ys ps : Int) =
        (factor x ps : Int) * deficit xs ys p := by
  have pos : largest x xs ys ps ∈ 0 :: ps.map (offer x xs ys (factor x ps)) :=
    List.max_mem (by simp)
  obtain ⟨p,m,e⟩ := List.mem_map.mp ((List.mem_cons.mp pos).resolve_left z)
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
  exact ⟨p,m,a,r,by rw [← e];exact pays m a r⟩

#print axioms shrink
#print axioms tight
end Short
end Counts

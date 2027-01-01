import CountRules
namespace Counts
variable {α : Type} {x : α} {xs : List α} {ys : List Nat}
variable {ps : System α} {p q : Rule α} {y d : Nat}

def cancel (x : α) (p q : Rule α) :=
  blend p q (-q.coeff x).toNat (p.coeff x).toNat

def project (x : α) (ps : System α) : System α :=
  ps.filter (fun q => q.coeff x ≤ 0) ++
    (ps.filter (fun p => 0 < p.coeff x)).flatMap fun p =>
      (ps.filter (fun q => q.coeff x < 0)).map (cancel x p)

def Bounds (x : α) (xs : List α) (ys : List Nat) (ps : System α) :=
  (∀ q ∈ ps, q.coeff x ≤ 0 → deficit xs ys q ≤ 0) ∧
  ∀ p ∈ ps, 0 < p.coeff x → ∀ q ∈ ps, q.coeff x < 0 →
    (-q.coeff x) * deficit xs ys p ≤ p.coeff x * (-deficit xs ys q)

theorem pairLaw (a : 0 < p.coeff x) (b : q.coeff x < 0) :
    Holds xs ys (cancel x p q) ↔
      (-q.coeff x) * deficit xs ys p ≤ p.coeff x * (-deficit xs ys q) := by
  unfold Holds cancel deficit
  rw [linear]
  simp only [blend,Int.natCast_add,Int.natCast_mul,Int.toNat_of_nonneg (show 0 ≤ -q.coeff x by omega),
    Int.toNat_of_nonneg (show 0 ≤ p.coeff x by omega)]
  grind

theorem projected :
    Solves xs ys (project x ps) ↔ Bounds x xs ys ps := by
  simp only [Solves,project,List.mem_append,List.mem_filter,decide_eq_true_eq,
    List.mem_flatMap,List.mem_map]
  constructor
  · intro h
    constructor
    · intro q m b
      have g := h q (.inl ⟨m,b⟩)
      unfold Holds at g
      unfold deficit
      omega
    intro p m a q n b
    exact (pairLaw a b).mp (h _ (.inr ⟨p,⟨m,a⟩,q,⟨n,b⟩,rfl⟩))
  rintro ⟨h,g⟩ q (⟨n,b⟩|⟨p,⟨m,a⟩,r,⟨k,b⟩,rfl⟩)
  · have t := h q n b
    unfold deficit at t
    unfold Holds
    omega
  exact (pairLaw a b).mpr (g p m a r k b)

theorem lower (t : Solves (x::xs) (y::ys) ps) : Solves xs ys (project x ps) := by
  apply projected.mpr
  constructor
  · intro q m b
    have h := (headLaw q y).mp (t q m)
    have := Int.mul_le_mul_of_nonneg_right b (show 0 ≤ (y:Int) by omega)
    grind
  intro p m a q n b
  have h := Int.mul_le_mul_of_nonneg_left ((headLaw p y).mp (t p m))
    (show 0 ≤ -q.coeff x by omega)
  have g := Int.mul_le_mul_of_nonneg_left ((headLaw q y).mp (t q n))
    (show 0 ≤ p.coeff x by omega)
  grind

#print axioms projected
#print axioms lower
end Counts

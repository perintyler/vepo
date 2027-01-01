import KernelVolume
namespace Envelope
namespace Kernel
open Copies Binary Length
variable {w : Word} {i j x y z c d m n k : Nat}

variable {A : Matrix}

theorem dominates (l : 2 ≤ n) (k : Nat) :
    sigma k (powers n) < powers n k := by
  induction k with
  | zero => simp [sigma,powers]
  | succ j ih =>
    rw [sigma]
    have e : powers n (j+1) = powers n j * n := Int.pow_succ ..
    have p : 0 ≤ powers n j := Int.pow_nonneg (by omega)
    have t := Int.mul_le_mul_of_nonneg_left (show (2:Int) ≤ n by omega) p
    omega

theorem partialSum (a : Orthogonal A n) (r : i<n) (h : k≤n) :
    -sigma k (powers n) ≤ sigma k (fun j => A i j * powers n j) := by
  induction k with
  | zero => simp [sigma]
  | succ k ih =>
    have := ih (by omega)
    have v : 0 ≤ powers n k := Int.pow_nonneg (by omega)
    rw [sigma,sigma]
    rcases a.sign i r k h with b|b <;> rw [b] <;> simp <;> omega

theorem positive (a : Orthogonal A n) (l : 2 ≤ n) (r : i<n) :
    0 < forward A n (powers n) i := by
  have t := partialSum (k:=n-1) a r (by omega)
  have e := dominates l (n-1)
  have g (f : Nat → Int) : sigma n f = sigma (n-1) f + f (n-1) := by
    cases n with
    | zero => omega
    | succ n => rfl
  unfold forward
  rw [g,a.last _ r,Int.one_mul];omega

def spell (f : Nat → Nat) : Nat → Word
  | 0 => []
  | d+1 => spell f d ++ List.replicate (f d) d

theorem letters (f : Nat → Nat) (d : Nat) :
    Over (· < d) (spell f d) ∧ ∀ i, i<d → (spell f d).count i = f i := by
  induction d with
  | zero => simp [spell,Over]
  | succ d ih =>
    rw [spell]
    constructor
    · intro i m
      rcases List.mem_append.mp m with t|t
      · exact Nat.lt_succ_of_lt (ih.1 i t)
      exact (List.mem_replicate.mp t).2.symm ▸ Nat.lt_succ_self _
    intro i a
    rw [List.count_append,List.count_replicate]
    by_cases e : d=i
    · subst i
      have z : d ∉ spell f d := fun m => Nat.lt_irrefl _ (ih.1 _ m)
      simp [List.count_eq_zero_of_not_mem z]
    simp [ih.2 i (by omega),e]

def copiesAt (A : Matrix) (n j : Nat) :=
  if j<n then n^j else (forward A n (powers n) (j-n)).toNat

def request (A : Matrix) (n : Nat) := spell (copiesAt A n) (n+n)

theorem prescribed (a : Orthogonal A n) (l : 2 ≤ n) :
    Shape A n (request A n) ∧ Mixed (request A n) ∧ (request A n).count 0 = 1 := by
  have t := (letters (copiesAt A n) (n+n)).2
  have f (j) (g : j<n) : (request A n).count j = n^j := by
    rw [request,t j (by omega),copiesAt,ite_eq_left g]
  have u (j) (g : j<n) : left (request A n) j = powers n j := by
    rw [left,f _ g,Int.natCast_pow];rfl
  have p : (request A n).count 0 = 1 := by rw [f _ (by omega),Nat.pow_zero]
  have q : (request A n).count 1 = n := by rw [f _ (by omega),Nat.pow_one]
  refine ⟨⟨?_,?_⟩,⟨0,List.count_pos_iff.mp (by omega),1,List.count_pos_iff.mp (by omega),
    by decide⟩,p⟩
  · intro i r
    have g : forward A n (left (request A n)) i = forward A n (powers n) i :=
      congr (fun j z => by rw [u j z])
    rw [g,right,request,t _ (by omega),copiesAt,ite_eq_right (by omega),Nat.add_sub_cancel_left]
    have := positive a l r
    omega
  intro i z
  rw [u _ z,u i (by omega),powers,powers,Int.pow_succ,Int.mul_comm]

#print axioms positive
#print axioms prescribed

end Kernel
end Envelope

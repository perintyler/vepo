import KernelBlocks
namespace Envelope
namespace Kernel
open Copies Binary Length
variable {w : Word} {i j x y z c d m n k : Nat}

variable {A : Matrix}

def Shape (A : Matrix) (n : Nat) (w : Word) :=
  (∀ i, i<n → right w n i = forward A n (left w) i) ∧
    ∀ i, i+1<n → left w (i+1) = n * left w i

theorem shape (a : Orthogonal A n) (o : Over (· < n+n) w) :
    Null (block A n) (height n) w ↔ Shape A n w := by
  have f (t : ∀ i, i<n → right w n i = forward A n (left w) i)
      (i : Nat) (h : i+1<n) :
      (w.map (block A n (n+i))).sum = -left w (i+1)+n*left w i := by
    rw [secondBlock A o h,← inverse a (show i<n by omega) (left w)]
    congr 1
    exact congr (fun j l => by rw [t j l])
  constructor
  · intro z
    have e (i) (l : i<n) : right w n i = forward A n (left w) i := by
      have t := z i (by unfold height;omega)
      rw [firstBlock A o l] at t
      omega
    refine ⟨e,fun i l => ?_⟩
    have y := z (n+i) (by unfold height;omega)
    rw [f e i l] at y;omega
  rintro ⟨t,u⟩ i l
  unfold height at l
  by_cases h : i<n
  · rw [firstBlock A o h,t _ h];omega
  obtain ⟨j,rfl⟩ := Nat.exists_eq_add_of_le (Nat.le_of_not_gt h)
  rw [f t j (by omega),u j (by omega)];omega

def powers (n i : Nat) : Int := (n : Int)^i

def volume (n : Nat) := (sigma n (powers n) + n * powers n (n-1)).toNat

theorem solution (t : Shape A n w) (i : Nat) (h : i<n) :
    left w i = powers n i * left w 0 := by
  induction i with
  | zero => simp [powers]
  | succ i ih =>
    rw [t.2 i h,ih (by omega)]
    unfold powers
    rw [Int.pow_succ]
    grind

theorem sumPositive (n k : Nat) : 0 ≤ sigma k (powers n) := by
  induction k with
  | zero => exact Int.le_refl _
  | succ k ih =>
    rw [sigma]
    exact Int.add_nonneg ih (Int.pow_nonneg (show 0≤(n:Int) by omega))

theorem volumeEq (n : Nat) :
    (volume n : Int) = sigma n (powers n) + n * powers n (n-1) := by
  have a : 0 ≤ (n : Int) * powers n (n-1) :=
    Int.mul_nonneg (by omega) (Int.pow_nonneg (show 0≤(n:Int) by omega))
  have := sumPositive n n
  unfold volume;omega

theorem lengthEq (a : Orthogonal A n) (l : 0<n) (o : Over (· < n+n) w)
    (t : Shape A n w) : w.length = volume n * w.count 0 := by
  have h : (w.length : Int) = sigma n (left w) + sigma n (right w n) := by
    rw [countAll o,segment];rfl
  rw [congr t.1,mass a l,congr (solution t),timesR,solution t (n-1) (by omega)] at h
  have e : (w.length : Int) = ((volume n * w.count 0 : Nat) : Int) := by
    rw [Int.natCast_mul,volumeEq,h]
    unfold left
    grind
  omega

theorem lower (a : Orthogonal A n) (l : 0<n) (o : Over (· < n+n) w)
    (m : Mixed w) (z : Null (block A n) (height n) w) :
    volume n ≤ w.length := by
  have e := lengthEq a l o ((shape a o).mp z)
  have p := size m
  by_cases h : w.count 0 = 0
  · rw [h,Nat.mul_zero] at e;omega
  rw [e];exact Nat.le_mul_of_pos_right _ (by omega)

#print axioms shape
#print axioms lengthEq
#print axioms lower

end Kernel
end Envelope

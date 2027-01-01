import IntSums
namespace Envelope
namespace Kernel
open Copies Binary Length
variable {w : Word} {i j x y z c d m n k : Nat}

structure Orthogonal (A : Matrix) (n : Nat) : Prop where
  sign : ∀ i, i<n → ∀ j, j<n → A i j=1 ∨ A i j= -1
  last : ∀ i, i<n → A i (n-1)=1
  inner : ∀ i, i<n → ∀ j, j<n →
    sigma n (fun r => A r i * A r j) = if i=j then (n : Int) else 0

def double (n : Nat) (A : Matrix) : Matrix := fun i j =>
  if i<n then (if j<n then A i j else A i (j-n))
  else (if j<n then -A (i-n) j else A (i-n) (j-n))

variable {A : Matrix}

theorem halves (n i j) (A : Matrix) :
    sigma (n+n) (fun r => double n A r i * double n A r j) =
      sigma n (fun r => A r (if i<n then i else i-n) * A r (if j<n then j else j-n)) +
      sigma n (fun r => (if i<n then -A r i else A r (i-n)) *
        (if j<n then -A r j else A r (j-n))) := by
  rw [segment]
  congr 1
  · apply congr
    intro r a
    simp [double,a];split <;> split <;> simp_all
  apply congr
  intro r _
  simp [double,show ¬n+r<n by omega]

theorem twice (o : Orthogonal A n) (l : 0<n) : Orthogonal (double n A) (n+n) := by
  constructor
  · intro i a j b
    unfold double
    have := o.sign
    split <;> split <;> grind
  · intro i a
    have h : n+n-1-n=n-1 := by omega
    simp only [double,ite_eq_right (show ¬n+n-1<n by omega),h]
    split
    · exact o.last i (by omega)
    exact o.last _ (by omega)
  intro i a j b
  rw [halves]
  by_cases e : i<n <;> by_cases f : j<n
  · simp [e,f,Int.neg_mul,Int.mul_neg,o.inner i e j f];split <;> omega
  · simp [e,f,Int.neg_mul,minus]
    split <;> omega
  · simp [e,f,Int.mul_neg,minus]
    split <;> omega
  simp [e,f,o.inner (i-n) (by omega) (j-n) (by omega)]
  split <;> split <;> omega

def had : Nat → Matrix
  | 0 => fun _ _ => 1
  | k+1 => double (2^k) (had k)

theorem hadLaw (k) : Orthogonal (had k) (2^k) := by
  induction k with
  | zero =>
    constructor
    · intros;exact .inl rfl
    · intros;rfl
    intro i a j b
    simp [had,sigma,show i=j by omega]
  | succ k ih =>
    rw [had,Nat.pow_succ,Nat.mul_two]
    exact twice ih (Nat.pow_pos (by decide))

#print axioms hadLaw

end Kernel
end Envelope

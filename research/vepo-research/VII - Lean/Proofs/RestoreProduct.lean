import RestoreTensor
namespace Occupancy
namespace Posterior
open Hall Hall.Seed Hall.Seed.Anonymous Batch Marginal Marginal.Stop Marginal.Stop.Many
open scoped Classical
variable {I X Y Z K : Type} {is js : List I} {obs : I → List X} {key : X → K}
variable {accept : I → Y → Prop} {choices : List Y} {n : Nat} {f g : Int}

namespace Restore
variable [DecidableEq X] [DecidableEq K] {i j : I} {x y : X} {k : K} {D : Nat}
variable {xs ys : List X} {row : K → List X}

omit [DecidableEq K] in
theorem compatible (p : proportional is obs key)
    (m : i∈is) (r : j∈is) (e : xs.map key=ys.map key) (n : Nat) :
    freq (draws (obs i) n) xs * freq (draws (obs j) n) ys=
    freq (draws (obs i) n) ys * freq (draws (obs j) n) xs := by
  induction n generalizing xs ys with
  | zero =>
    cases xs <;> cases ys <;> simp [draws,freq]
  | succ n ih =>
    cases xs with
    | nil =>
      have : ys=[] := by simpa using e.symm
      rw [this]
    | cons x xs =>
      cases ys with
      | nil => simp at e
      | cons y ys =>
        have a := List.cons.inj e
        have w := ih a.2
        have z (i : I) (x : X) (l : List X) :
            freq (draws (obs i) (n+1)) (x::l)=
              (obs i).count x * freq (draws (obs i) n) l :=
          frequency _ _ _ _
        rw [z,z,z,z,Nat.mul_mul_mul_comm,p i m j r x y a.1,w,Nat.mul_mul_mul_comm]

omit [DecidableEq K] in
theorem productLaw (n : Nat) :
    universal is (Powers.words obs n) (List.map key) ↔ n=0 ∨ universal is obs key := by
  simp only [universalLaw,binaryLaw,factorLaw]
  constructor
  · intro p
    by_cases q : n=0
    · exact Or.inl q
    right
    intro i m j r x y e
    have a := p i m j r (List.replicate n x) (List.replicate n y) (by simp [e])
    change freq (draws (obs i) n) _ * freq (draws (obs j) n) _ =
      freq (draws (obs i) n) _ * freq (draws (obs j) n) _ at a
    rw [diagonalCount,diagonalCount,diagonalCount,diagonalCount,
      ← Nat.mul_pow,← Nat.mul_pow] at a
    exact (Nat.pow_left_inj q).mp a
  rintro (rfl|p) i m j r xs ys e
  · simp only [Powers.words,draws,Nat.mul_comm]
  exact compatible p m r e _

#print axioms productLaw
end Restore
end Posterior
end Occupancy

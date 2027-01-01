import TagActive
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

theorem addEnabled (p q : Nat) (x y z : Prop) (ws : List Word) :
    hits ws (enabled p q x y z)=
      hits ws (fun w => Below w (front p q 0 0))*num x +
      hits ws (fun w => Below w (front p q 0 1))*num y +
      hits ws (fun w => Below w (front p q 1 0))*num y +
      hits ws (fun w => Below w (front p q 1 1))*num z -
      hits ws (fun w => Below w (front p q 0 0) ∧ Below w (front p q 0 1))*num (x∧y) -
      hits ws (fun w => Below w (front p q 1 0) ∧ Below w (front p q 1 1))*num (y∧z) -
      hits ws (fun w => Below w (front p q 0 1) ∧ Below w (front p q 1 0))*num y -
      hits ws (fun w => Below w (front p q 0 0) ∧ Below w (front p q 1 1))*num (x∧z) +
      hits ws (fun w => Below w (front p q 0 0) ∧ Below w (front p q 1 0))*num (x∧y∧z) := by
  induction ws with
  | nil => simp [hits]
  | cons w ws ih =>
    have h := expand _ _ _ _ x y z (sameZero p q w)
    simp only [step,ih,Int.add_mul]
    unfold enabled
    unfold num at h ⊢
    omega

noncomputable def total (p q : Nat) (x y z : Prop) :=
  (2:Int)^(p+q)*high x y z - 2^p*mid x y z - 2^(q-1)*low x y z + unit x y z

#print axioms addEnabled
end Tags
end EndTrim

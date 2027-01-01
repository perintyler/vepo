import TagMasks
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

def active (A B C D x y z : Prop) :=
  A ∧ x ∨ B ∧ y ∨ C ∧ y ∨ D ∧ z

theorem expand (A B C D x y z : Prop) (eq : A ∧ C ↔ B ∧ D) :
    num (active A B C D x y z)=
      num A * num x + num B * num y + num C * num y + num D * num z -
      num (A∧B)*num (x∧y) - num (C∧D)*num (y∧z) -
      num (B∧C)*num y - num (A∧D)*num (x∧z) +
      num (A∧C)*num (x∧y∧z) := by
  by_cases a : A <;> by_cases b : B <;> by_cases c : C <;> by_cases d : D <;>
    simp [active,num,a,b,c,d] at eq ⊢ <;> grind

def enabled (p q : Nat) (x y z : Prop) (l : Word) :=
  active (Below l (front p q 0 0)) (Below l (front p q 0 1))
    (Below l (front p q 1 0)) (Below l (front p q 1 1)) x y z

theorem sameZero (p q : Nat) (l : Word) :
    Below l (front p q 0 0) ∧ Below l (front p q 1 0) ↔
      Below l (front p q 0 1) ∧ Below l (front p q 1 1) := by
  rw [together (frontSize (by decide) (by decide)) (frontSize (by decide) (by decide))
    (columnPair (by decide)),together (frontSize (by decide) (by decide))
    (frontSize (by decide) (by decide)) (columnPair (by decide))]

#print axioms expand
end Tags
end EndTrim

import WindowMeet
namespace EndTrim
namespace Layers
namespace Window
open Graph Tags
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

variable {ms w u v : Word} {r s D K P : Nat} {A : Nat → Prop}

def shared (ms : Word) (q : Nat) (xs : List Nat) := combine ms q (xs++[q])

theorem withEnd (h : fits q xs) : fits q (xs++[q]) := by
  intro i a
  rcases List.mem_append.mp a with b|b
  · exact h i b
  simp at b;omega

theorem sharedLaw (h : fits q xs) :
    Below w (shared ms q xs) ↔ ends ms q w ∧ ∀ i∈xs, atShift ms q i w := by
  rw [shared,combineLaw (withEnd h)]
  rw [List.forall_mem_append]
  simp [ends,atShift,and_assoc,and_comm]

theorem mass (h : fits q xs) :
    weight (fullList ms q) (ends ms q) (atShift ms q) xs=
      power ((shared ms q xs).count true) := by
  unfold weight hits power
  rw [←cubeSize]
  apply congrArg Int.ofNat
  apply cardinal (List.Pairwise.filter _ (unique _ _)) (separateBits _)
  intro w
  simp only [List.mem_filter,decide_eq_true_eq,cubeLaw,sharedLaw h]
  refine ⟨And.right,fun a => ⟨member ?_,a⟩⟩
  simpa [atShift] using a.1.1

#print axioms mass
end Window
end Layers
end EndTrim

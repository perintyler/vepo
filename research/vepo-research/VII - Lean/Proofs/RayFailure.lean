import RayClipLaw
namespace Envelope
namespace LiteralTest
namespace Rays
open Menus Winners Copies
variable {I : Nat → Prop} {H G : Row} {T U : Table} {i j n m c D : Nat} {ts : List Item}

variable {xs ys : List Token} {t : Token}

namespace Clip
variable {p q k : Nat}

def query : List Token := [.old 2,.pair 3 2 4]

theorem witness : first (run 1 query) 1 ∧ ¬first (run 2 query) 1 := by
  have a : run 1 query 1=some 4 := by decide
  have b : run 1 query 0=some 5 := by decide
  have d : run 2 query 1=some 5 := by decide
  have e : run 2 query 0=some 5 := by decide
  constructor
  · refine ⟨4,a,?_⟩
    intro i k t
    rcases restrict (by simp [query]) t with rfl|rfl
    · rw [b] at t
      exact Or.inl ((Option.some.inj t) ▸ (show 4<5 by decide))
    rw [a] at t
    exact Or.inr ⟨Option.some.inj t,Nat.le_refl _⟩
  rintro ⟨n,p,r⟩
  have y := r _ _ e
  rw [d] at p
  simp only [Option.some.injEq] at p
  unfold Before at y
  omega

theorem fails : short (f 1) 2 ∧ short (f 2) 2 ∧ Off V (row 1) (row 2) ∧
    Pure V (closed V (row 1)) (closed V (row 2)) ∧
    (∀ xs, (∀ t∈xs, clipped t) → 2≤xs.length →
      ∀ c, first (run 1 xs) c ↔ first (run 2 xs) c) ∧ ¬Equivalent V (row 1) (row 2) := by
  refine ⟨smallF (by decide),smallF (by decide),sameOff _ _,pureSame,
    fun _ v l _ => agreeShort v l,?_⟩
  intro z
  have t := (basicLaw (validF _) (validF _)).mp
    (((Menus.law (bounded _) (bounded _)).mp z).2.2)
  have v : plain V query := by simp [plain,V,query,basic]
  exact witness.2 ((t _ v ⟨2,by simp [query]⟩ (by decide) 1).mp witness.1)

#print axioms fails
end Clip
end Rays
end LiteralTest
end Envelope

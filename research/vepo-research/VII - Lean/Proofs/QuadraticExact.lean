import QuadraticGate
namespace Multilinear
namespace Quadratic
open Influence Cut
variable {i j n k d p q r : Nat} {f g : Signal} {x s : Word}

theorem equality (p q d : Nat) (h : d≤2) : attain p q d (cap p q d) := by
  by_cases e : d=2
  · subst d
    change attain p q 2 (2^min (min p q) 2)
    have b : min (min p q) 2=0 ∨ min (min p q) 2=1 ∨ min (min p q) 2=2 := by omega
    rcases b with a|a|a <;> rw [a]
    · exact one p q 2
    · exact enlarge two (by omega) (by omega)
    exact enlarge four (by omega) (by omega)
  have b : d*2^(d-1)/2=0 := by
    have u : d=0 ∨ d=1 := by omega
    rcases u with rfl|rfl <;> decide
  rw [cap,b,Nat.min_zero,Nat.pow_zero]
  exact one p q d

theorem universal (h : d≤2) :
    (∀ f, binary (p+q) f → degreeLE (p+q) d f → Cut.width p q f k) ↔ cap p q d≤k := by
  constructor
  · intro z
    obtain ⟨f,b,a,u⟩ := equality p q d h
    exact u k (z f b a)
  intro u f b a
  obtain ⟨fs,l,e⟩ := budget (p:=p) (q:=q) a b
  exact ⟨fs,Nat.le_trans l u,e⟩

theorem gap : cap 3 3 2=4 ∧ formula 3 3 2=5 ∧ cap 1 1 1=1 ∧ formula 1 1 1=2 := by
  decide

theorem separation : (∀ f, binary 6 f → degreeLE 6 2 f → Cut.width 3 3 f 4) ∧
    ∃ g, degreeLE 6 2 g ∧ ¬Cut.width 3 3 g 4 := by
  obtain ⟨g,l,b⟩ := (exactPrice 3 3 2).2
  exact ⟨(universal (p:=3) (q:=3) (d:=2) (k:=4) (by decide)).mpr (by decide),
    g,l,fun u => (by decide : ¬formula 3 3 2≤4) ((b 4).mp u)⟩

#print axioms universal
#print axioms separation
end Quadratic
end Multilinear

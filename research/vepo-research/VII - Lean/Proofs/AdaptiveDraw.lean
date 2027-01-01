import AdaptiveDepth
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Adaptive

variable {us : List Nat} {n : Nat} {p : Plan}

def draw (t : Word) (us : List Nat) : Nat → List Site → Option Plan
  | 0, ss => if (network t ss).isSome then some .leaf else none
  | n+1, ss =>
    if (network t ss).isSome then some .leaf else
      us.findSome? fun i => do
        let l ← draw t us n (branchAt ss i false)
        let h ← draw t us n (branchAt ss i true)
        pure (.ask i l h)

theorem selected {A B : Type} {ls : List A} {g : A → Option B} {b : B}
    (h : ls.findSome? g=some b) : ∃ i∈ls, g i=some b := by
  obtain ⟨l,i,r,rfl,m,_⟩ := List.findSome?_eq_some_iff.mp h
  exact ⟨i,by simp,m⟩

theorem drawValid (a : draw t us n ss=some p) :
    allowed us p ∧ Valid (energy t ss) p ∧ depth p≤n := by
  induction n generalizing ss p with
  | zero =>
    rw [draw] at a
    split at a
    · rename_i e
      cases a
      exact ⟨trivial,switchTest.mp e,Nat.le_refl _⟩
    contradiction
  | succ n ih =>
    rw [draw] at a
    split at a
    · rename_i e
      cases a
      exact ⟨trivial,switchTest.mp e,Nat.zero_le _⟩
    obtain ⟨i,m,h⟩ := selected a
    simp only [bind,Option.bind_eq_some_iff,Option.pure_def,Option.some.injEq] at h
    obtain ⟨l,r,g,b,rfl⟩ := h
    obtain ⟨c,d,e⟩ := ih r
    obtain ⟨w,x,y⟩ := ih b
    rw [branchLaw] at d x
    exact ⟨⟨m,c,w⟩,⟨d,x⟩,by rw [depth];omega⟩

theorem drawLaw :
    (draw t us n ss).isSome=true ↔ Within (energy t ss) us n := by
  constructor
  · intro h
    obtain ⟨p,e⟩ := Option.isSome_iff_exists.mp h
    exact (withinLaw ..).mpr ⟨_,drawValid e⟩
  induction n generalizing ss with
  | zero =>
    rw [Within,Ready,← switchTest,draw]
    intro h; simp [h]
  | succ n ih =>
    rw [Within,draw]
    split
    · simp
    rename_i d
    rintro (p|⟨i,m,l,r⟩)
    · exact (d (switchTest.mpr p)).elim
    rw [← branchLaw] at l r
    obtain ⟨p,e⟩ := Option.isSome_iff_exists.mp (ih l)
    obtain ⟨q,b⟩ := Option.isSome_iff_exists.mp (ih r)
    rw [Option.isSome_iff_ne_none,ne_eq,List.findSome?_eq_none_iff]
    intro u
    specialize u i m
    simp [e,b] at u

#print axioms drawLaw
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

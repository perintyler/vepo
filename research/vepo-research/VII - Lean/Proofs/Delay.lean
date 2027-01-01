import Fading
namespace Diagnostic
open Shared Receipts Receipts.Policy Classical
variable {P K C L : Type} {n : Nat} {D : Signal P C} {k : P → K} {t A f g : Mask P}
  {R : Family P} {v w : K → L}

theorem delay (p : Find D n R) : Ready D k (n+1) R A := by
  induction n generalizing A R with
  | zero =>
    have h : one R := p
    by_cases z : ∃ f, R f
    · obtain ⟨f,b⟩ := z
      refine ⟨live f,⟨fun i j x y => h _ _ x.1 y.1,?_⟩,
        fun _ i j x y => h _ _ x.1 y.1⟩
      intro i a x m
      cases h i f a.1 b
      exact ⟨x,Or.inr m,rfl⟩
    · exact ⟨nilMask,⟨fun i j x y => h _ _ x.1 y.1,
        fun i x => False.elim (z ⟨i,x.1⟩)⟩,fun _ i j x y => h _ _ x.1 y.1⟩
  | succ n ih =>
    obtain ⟨t,s,b⟩ := p
    exact ⟨t,ih s,fun c => forget (ih (A:=A) (b c))⟩

theorem dichotomyD (v0 : L) (varied : Variety L) (p : Find D n R) :
    ∃ tree : Query P C L (n+2), ExactD D k (withNone R) tree :=
  (complete v0 varied).mpr (liveEnd (delay p))

theorem twoWorlds (h : pair R f g) (gap : Hard k R) :
    Ready D k 1 R A := by
  obtain ⟨a,b,z⟩ := h
  have e : ∀ i, yes R (live f) i → i=f := by
    intro i m
    apply Classical.byContradiction
    intro v
    exact gap f i a m.1 (Ne.symm v) (fun x r => ⟨x,⟨r,m.2 x r⟩,rfl⟩)
  refine ⟨live f,⟨fun i j x y => (e i x).trans (e j y).symm,?_⟩,?_⟩
  · intro i m x r
    cases e i m
    exact ⟨x,.inr r,rfl⟩
  · have q : ∀ c i, bucket D R (live f) c i → i=g := by
      intro c i m
      exact (z i m.1).resolve_left (by rintro rfl; exact m.2.1 (fun _ t => t))
    exact fun c i j x y => (q c i x).trans (q c j y).symm

namespace Fading
theorem sharp (v0 : L) (varied : Variety L) :
    Find fade 1 states ∧
    ¬(∃ tree : Query X Prop L 2, ExactD fade id (withNone states) tree) ∧
    ∃ tree : Query X Prop L 3, ExactD fade id (withNone states) tree := by
  rw [exactCondition v0 varied proper (hardOfGap gaps)]
  exact ⟨identify,blocked,dichotomyD v0 varied identify⟩

#print axioms sharp
end Fading
#print axioms delay
#print axioms twoWorlds
end Diagnostic

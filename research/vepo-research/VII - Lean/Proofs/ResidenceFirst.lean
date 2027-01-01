import ResidenceHorizon
namespace Cache
namespace Residence
open Envelope Envelope.HistoryFrontierTags
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

def First (n : Nat) (E : Type) (src : Cap X) (dst : Cap K) (f : X → K) :=
  ¬Within n E src dst f ∧ ∀ m, m<n → Within m E src dst f

def Obstruction (l : List X) (src : Cap X) (dst : Cap K) (f : X → K) :=
  Fits src l ∧ ¬Fits dst (pack f l)

theorem first {n : Nat} :
    First n E src dst f ↔ ∃ l, Obstruction l src dst f ∧ 2*l.length=n ∧
      ∀ p, Obstruction p src dst f → l.length≤p.length := by
  constructor
  · rintro ⟨z,w⟩
    have b : ∀ p, Obstruction p src dst f → n≤2*p.length := by
      intro p q
      exact Nat.le_of_not_gt fun v => q.2
        (necessary (w _ v) p q.1 (Nat.le_refl _))
    apply Classical.byContradiction
    intro e
    apply z
    apply horizon.mpr
    intro l v a
    apply Classical.byContradiction
    intro x
    have u : Obstruction l src dst f := ⟨v,x⟩
    have := b l u
    exact e ⟨l,u,by omega,fun p q => by have := b p q;omega⟩
  rintro ⟨l,v,rfl,b⟩
  refine ⟨fun h => v.2 (necessary h l v.1 (Nat.le_refl _)),?_⟩
  intro m t
  apply horizon.mpr
  intro p q a
  apply Classical.byContradiction
  intro e
  have := b p ⟨q,e⟩
  omega

#print axioms first
end Residence
end Cache

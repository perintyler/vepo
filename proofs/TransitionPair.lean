import TransitionLower
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Transition
open Mean.Ratio
variable {m d j i : Nat} {us vs : List Nat}

def hardPair (us vs : List Nat) (T b : Nat) :=
  side T us vs ∧ ∀ (Z : Type) (seeds : List Z) (n : Nat)
    (est : List (Record Nat) → Z → Int × Int), 0<seeds.length →
      succeeds (report us) n seeds est (gain us b) →
      succeeds (report vs) n seeds est (gain vs b) → requirement T b n

theorem designLaw (t : 64≤T) (w : late T b) (h : Design T b m j d) :
    hardPair (world m j d low) (world m j d high) T b := by
  have a := identity h.common h.mass
  refine ⟨a,?_⟩
  intro Z seeds n est p u v
  have l := a.1
  have e := conflict t w h
  rw [worldLaw] at l u
  rw [worldLaw] at v
  rw [worldLaw,worldLaw] at e
  rw [List.length_append] at l
  have s := rareSize (us:=low) m j d (Or.inl rfl)
  have r := rareSize (us:=high) m j d (Or.inr rfl)
  have k := sampleLaw (apart m j d low) (apart m j d high) e
    (s.trans r.symm) (by omega) p u v
  rw [l,s] at k
  exact lower t h k

theorem obstruction (t : 64≤T) (w : late T b) :
    ∃ us vs, hardPair us vs T b := by
  obtain ⟨_,_,_,h⟩ := existsDesign t w
  exact ⟨_,_,designLaw t w h⟩

#print axioms obstruction
end Transition
end Marginal
end Occupancy

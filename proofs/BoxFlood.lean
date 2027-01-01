import BoxPatterns
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
namespace Fixed
variable {k : Nat}
variable {z : Nat}

namespace Jump
variable {bD : Bool} {V : Winners.Table}
variable {A C : Winners.Table}

def candidates (ids : Word) (B : Nat) (bD : Bool) (T : Winners.Table) :=
  (patterns ids B T (List.range B)).filter fun U =>
    feasible ids B bD U && Guarded.run Guarded.localQuery ids (List.range B) (List.range B) T U

theorem covers (a : Real ids B T E) (b : State ids B bD U F)
    (s : Edits.Same ids (List.range B) T U) :
    ∃ V∈candidates ids B bD T, Edits.Agree ids (List.range B) U V := by
  obtain ⟨V,m,h⟩ := patternsLaw a b.1 s (List.range B) (fun _ e => List.mem_range.mp e)
  exact ⟨V,List.mem_filter.mpr ⟨m,Bool.and_eq_true_iff.mpr
    ⟨feasibleLaw.mpr ⟨F,reflect b.1 h,b.2⟩,Guarded.localLaw.mpr
      (Edits.trans s (Edits.sameAgree h))⟩⟩,h⟩

def adjacent (ids : Word) (B : Nat) (bD : Bool) (T U : Winners.Table) :=
  insertTest ids B bD T U || insertTest ids B bD U T

theorem adjacentLaw : adjacent ids B bD T U=true ↔
    Insert ids B bD T U ∨ Insert ids B bD U T := by
  rw [adjacent,Bool.or_eq_true,insertLaw,insertLaw]

def visited (ids : Word) (B : Nat) (bD : Bool) (T : Winners.Table) :=
  Flood.run (adjacent ids B bD) T (candidates ids B bD T)

def Seen (ids : Word) (B : Nat) (bD : Bool) (T U : Winners.Table) :=
  ∃ V∈visited ids B bD T, Edits.Agree ids (List.range B) U V

theorem sound (a : State ids B bD T E) (h : Seen ids B bD T U) : Link ids B bD T U := by
  have g : ∀ X∈visited ids B bD T, Link ids B bD T X := by
    apply Flood.invariant
    · intro x m
      obtain rfl := List.mem_singleton.mp m
      exact .stay a a
    intro y _ x s h
    rcases adjacentLaw.mp h with u|v
    · exact .join s (.move u)
    exact .join s (.back (.move v))
  obtain ⟨V,m,e⟩ := h
  have w := g V m
  obtain ⟨F,b⟩ := (endpoints w).2
  exact .join w (.stay b ⟨reflect b.1 (fun _ r => (e _ r).symm),b.2⟩)

theorem step (a : Real ids B T E) (s : Edits.Same ids (List.range B) T U)
    (h : Seen ids B bD T U) (g : adjacent ids B bD U V=true) : Seen ids B bD T V := by
  have w : Link ids B bD U V := by
    rcases adjacentLaw.mp g with u|v
    · exact .move u
    exact .back (.move v)
  obtain ⟨_,b⟩ := (endpoints w).2
  obtain ⟨X,m,e⟩ := h
  obtain ⟨Y,n,f⟩ := covers a b (Edits.trans s (invariant w))
  refine ⟨Y,(Flood.complete (Nat.le_refl _)).2 Y n X m (adjacentLaw.mpr ?_),f⟩
  exact Or.imp (fun t => congruent t e f) (fun t => congruent t f e) (adjacentLaw.mp g)

#print axioms covers
#print axioms sound
#print axioms step
end Jump
end Fixed
end Geometry
end Rewire
end Envelope

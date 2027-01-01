import QuotientInsert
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

inductive Link (ids : Word) (B : Nat) (bD : Bool) : Winners.Table → Winners.Table → Prop
  | stay {E : Graph} {T U : Winners.Table} : State ids B bD T E → State ids B bD U E → Link ids B bD T U
  | move {T U : Winners.Table} : Insert ids B bD T U → Link ids B bD T U
  | back {T U : Winners.Table} : Link ids B bD T U → Link ids B bD U T
  | join {T U V : Winners.Table} : Link ids B bD T U → Link ids B bD U V → Link ids B bD T V

theorem endpoints (w : Link ids B bD T U) :
    (∃ E, State ids B bD T E) ∧ (∃ F, State ids B bD U F) := by
  induction w with
  | stay a b => exact ⟨⟨_,a⟩,_,b⟩
  | move t =>
    obtain ⟨_,_,a,b,_⟩ := realizesStep t
    exact ⟨⟨_,a⟩,_,b⟩
  | back _ h => exact h.symm
  | join _ _ h g => exact ⟨h.1,g.2⟩

theorem lift (w : Link ids B bD T U) (a : State ids B bD T E) (b : State ids B bD U F) :
    Toggles (visible ids) B (Mode bD) E F := by
  induction w generalizing E F with
  | stay h g => exact .join (within a h) (within g b)
  | move t =>
    obtain ⟨_,_,h,g,p⟩ := realizesStep t
    exact .join (within a h) (.join p (within g b))
  | back _ h => exact .back (h b a)
  | join t _ h g =>
    obtain ⟨_,s⟩ := (endpoints t).2
    exact .join (h a s) (g s b)

theorem expand (a : State ids B bD T E) (b : State ids B bD U F)
    (p : Edits.Same ids (List.range B) T U) (o : One E F x)
    (t : ∀ j, j≠y → (E x j ↔ F x j)) (u : ¬E x y) (v : F x y) :
    Insert ids B bD T U := by
  let r : Request := ⟨ids,B,T,U,[(x,y)]⟩
  have e : union E (H r)=F := by
    funext i j
    apply propext
    by_cases h : i=x
    · subst i
      by_cases g : j=y
      · subst j;simp [union,v,H,r]
      simp [union,H,r,g,t j g]
    simp [union,H,r,h,o i h j]
  refine ⟨p,x,y,E,⟨a.1,?_,?_⟩,?_⟩
  · rw [e];exact b.1
  · intro i j z w
    simp [H] at w
    obtain ⟨rfl,rfl⟩ := w
    exact u z
  rw [e];exact b.2

theorem projectMove (a : State ids B bD T E) (b : State ids B bD U F)
    (p : Edits.Same ids (List.range B) T U) (o : One E F x)
    (t : ∀ j, j≠y → (E x j ↔ F x j)) (u : E≠F) :
    Link ids B bD T U := by
  have d : ¬(E x y ↔ F x y) := by
    intro s
    apply u
    funext i j
    apply propext
    by_cases h : i=x
    · subst i
      by_cases g : j=y
      · subst j;exact s
      exact t j g
    exact o i h j
  by_cases f : E x y
  · exact .back (.move (expand b a (Edits.symm p) (fun _ h _ => (o _ h _).symm)
      (fun _ h => (t _ h).symm) (fun g => d (iff_of_true f g)) f))
  exact .move (expand a b p o t f (Classical.byContradiction fun g => d (iff_of_false f g)))

#print axioms lift
#print axioms projectMove
end Jump
end Fixed
end Geometry
end Rewire
end Envelope

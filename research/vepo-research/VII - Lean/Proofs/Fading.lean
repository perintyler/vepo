import LocalShift
namespace Diagnostic
namespace Fading
open Shared Receipts Receipts.Policy Classical
abbrev X := Fin 4

def dead (i : X) : Mask X := fun x => x=i
def states : Family X := fun f => f=dead 0 ∨ f=dead 1 ∨ f=dead 2
def probe : Mask X := fun x => x=0 ∨ x=1
def fade : Signal X Prop := fun t f => t=probe ∧ f 0

theorem proper : ∀ f, states f → f≠nilMask := by
  have e (i : X) : dead i ≠ nilMask := fun h =>
    (show nilMask i → False from fun a => a) (h ▸ (show dead i i from rfl))
  rintro _ (rfl|rfl|rfl) <;> exact e _

theorem gaps : Gap id states := by
  have z (i j : X) (h : dead i≠dead j) :
      ∃ x, ¬dead i x ∧ ∀ y, id y=id x → dead j y :=
    ⟨j,fun a => h (congrArg dead (show j=i from a).symm),fun _ a => a⟩
  rintro _ _ (rfl|rfl|rfl) (rfl|rfl|rfl) <;> exact z _ _

theorem identify : Find fade 1 states := by
  have a : ¬Clear probe (dead 0) := fun h => h 0 (.inl rfl) rfl
  have b : ¬Clear probe (dead 1) := fun h => h 1 (.inr rfl) rfl
  have c : Clear probe (dead 2) := by
    rintro x (rfl|rfl) <;> unfold dead <;> decide
  have e : ∀ f, yes states probe f → f=dead 2 := by
    rintro f ⟨rfl|rfl|rfl,h⟩
    · exact False.elim (a h)
    · exact False.elim (b h)
    · rfl
  refine ⟨probe,fun i j m n => (e i m).trans (e j n).symm,?_⟩
  intro p i j x y
  have eq := x.2.2.trans y.2.2.symm
  have fi := x.2.1
  have fj := y.2.1
  have l : fade probe (dead 0) ≠ fade probe (dead 1) := fun h =>
    (by unfold dead; decide : ¬dead 1 0) ((h ▸ (show fade probe (dead 0) from ⟨rfl,rfl⟩) :
      fade probe (dead 1))).2
  rcases x.1 with rfl|rfl|rfl <;> rcases y.1 with rfl|rfl|rfl <;> grind

theorem blocked : ¬Ready fade id 1 states nilMask := by
  rintro ⟨t,s,b⟩
  by_cases e : t=probe
  · subst t
    have a : yes states probe (dead 2) := by
      refine ⟨Or.inr (Or.inr rfl),?_⟩
      rintro x (rfl|rfl) <;> unfold dead <;> decide
    obtain ⟨y,h,z⟩ := s.2 _ a 3 (by unfold dead; decide)
    change y=(3 : X) at z
    subst y
    exact (by unfold add nilMask probe; decide : ¬add (nilMask : Mask X) probe 3) h
  have f (i : X) (a : states (dead i)) :
      yes states t (dead i) ∨ bucket fade states t False (dead i) := by
    by_cases l : Clear t (dead i)
    · exact .inl ⟨a,l⟩
    · exact .inr ⟨a,l,by simp [fade,e]⟩
  have j : one (bucket fade states t False) := b False
  have y := s.1
  have inj (u v : X) (k : dead u=dead v) : u=v := (congrFun k u).mp rfl
  have a := f 0 (.inl rfl)
  have c := f 1 (.inr (.inl rfl))
  have d := f 2 (.inr (.inr rfl))
  unfold one at j y
  grind

#print axioms blocked
end Fading
end Diagnostic

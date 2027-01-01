import MaskGlobal
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {ms : List (Feature S)}

variable {groups : List (Group X S)} {g' : Group X S} {bits ls rs : List (S → Bool)}

theorem increment (v : valid groups) (m : g'.2≠[]) :
    rank ((g'::groups).flatMap outputs)=rank (groups.flatMap outputs) ↔
      given (fields groups) (test g'.1) (localCols g') := by
  have p : valid (g'::groups) := by
    refine ⟨by simp,?_⟩
    intro b n
    rcases List.mem_cons.mp n with rfl|l
    · exact m
    exact v.2 _ l
  have e : rank (pack (fields (g'::groups)))=rank (pack (liftGroup g'::fields groups)) := by
    apply same <;> apply holds <;> simp [fields] <;> grind
  rw [rankLaw p,rankLaw v,e]
  exact marginal

theorem baseUnit (groups : List (Group X S)) : unital (groups.map liftGroup) := by
  intro b m
  exact fieldsUnital groups _ (List.mem_cons_of_mem _ m)

theorem tagCriterion [Nonempty X] (v : valid groups) (m : g'.2≠[])
    (w : tiny X ∨ clearMasks ((groups.map Prod.fst).map test)) :
    rank ((g'::groups).flatMap outputs)=rank (groups.flatMap outputs) ↔
      Span (eligible (fields groups) (localCols g')) (test g'.1) := by
  rw [increment v m]
  constructor
  · intro h
    have r : tiny X ∨ clearMasks (masks (groups.map liftGroup)) := by
      simpa [masks,Function.comp_def,liftGroup] using w
    rcases taggedCase (baseUnit groups) r h with l|p
    · obtain ⟨x⟩ := ‹Nonempty X›
      have y := l (ones X) List.mem_cons_self x
      simp [ones] at y
    exact p
  exact includeEligible

def precise (X : Type) (bits : List (S → Bool)) :=
  ∀ groups : List (Group X S), groups.map Prod.fst=bits → valid groups →
    ∀ g : Group X S, g.2≠[] →
      (rank ((g::groups).flatMap outputs)=rank (groups.flatMap outputs) ↔
        Span (eligible (fields groups) (localCols g)) (test g.1))

#print axioms tagCriterion
end Schedule
end Shared

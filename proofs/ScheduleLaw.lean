import ScheduleFields
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {groups : List (Group X S)}

def rich (groups : List (Group X S)) := free (ones S::groups.map (fun b => test b.1))

noncomputable def amount (groups : List (Group X S)) :=
  1+(groups.map (fun b => rank (localCols b))).sum

theorem fieldsUnital (groups : List (Group X S)) : unital (fields groups) := by
  intro b m
  rcases List.mem_cons.mp m with rfl|e
  · exact .feature (by simp)
  obtain ⟨g,_,rfl⟩ := List.mem_map.mp e
  exact .feature (by simp [liftGroup,localCols])

theorem constantCost [Nonempty X] : rank [ones X]=1 := by
  apply (full (fs:=[ones X])).mpr
  refine ⟨fun p => ?_,trivial⟩
  obtain ⟨x⟩ := ‹Nonempty X›
  obtain ⟨_,m,_⟩ := nonzero p (show ones X x≠0 by unfold ones;grind)
  cases m

theorem account [Nonempty X] (groups : List (Group X S)) :
    total (fields groups)=amount groups := by
  simp [total,fields,amount,constantCost,Function.comp_def,liftGroup]

theorem rankLaw (p : valid groups) : rank (groups.flatMap outputs)=rank (pack (fields groups)) :=
  same (readFlags p (self _)) (emitFlags _)

theorem taggedLaw [Nonempty X] (p : valid groups) :
    rank (groups.flatMap outputs)≤amount groups ∧
    (rank (groups.flatMap outputs)=amount groups ↔ rich groups) := by
  rw [rankLaw p,← account]
  refine ⟨ceiling _,?_⟩
  rw [exactRank (fieldsUnital _)]
  simp [masks,fields,rich,Function.comp_def,liftGroup]

theorem exactBudget [Nonempty X] (p : valid groups) (r : rich groups) :
    (∃ fs, covers fs (groups.flatMap outputs) ∧ fs.length≤k) ↔ amount groups≤k := by
  rw [price,(taggedLaw p).2.mpr r]

theorem saving [Nonempty X] (p : valid groups) :
    (∃ fs, covers fs (groups.flatMap outputs) ∧ fs.length<amount groups) ↔ ¬rich groups := by
  obtain ⟨u,v⟩ := taggedLaw p
  rw [← v]
  constructor
  · rintro ⟨fs,c,h⟩
    have := price.mp (show ∃ us, covers us (groups.flatMap outputs) ∧ us.length≤fs.length from
      ⟨_,c,Nat.le_refl _⟩)
    omega
  intro h
  exact ⟨_,(choiceLaw _).2.1,show rank (groups.flatMap outputs)<amount groups by omega⟩

#print axioms taggedLaw
#print axioms exactBudget
#print axioms saving
end Schedule
end Shared

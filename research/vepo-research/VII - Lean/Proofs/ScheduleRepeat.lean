import ScheduleTight
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

def hot (b : Bool) : Feature Bool := fun x => if x=b then 1 else 0

def duplicated : List (Block Bool Bool) :=
  [(ones Bool,[hot false]),(ones Bool,[hot true])]

theorem different (b : Bool) : ¬covers [hot b] [hot false,hot true] := by
  intro c
  have a : Span [hot b] (hot (!b)) := c _ (by cases b <;> simp)
  obtain ⟨g,m,p⟩ := nonzero (x:=!b) a (by simp [hot])
  obtain rfl := List.mem_singleton.mp m
  exact p (by cases b <;> simp [hot])

theorem obstruction :
    rank (pack ((ones Bool,[hot false,hot true])::duplicated))=rank (pack duplicated) ∧
    ¬Span (eligible duplicated [hot false,hot true]) (ones Bool) ∧
    hot false false≠0 := by
  refine ⟨same (includeAll (by simp [pack,duplicated]))
    (includeAll (by simp [pack,duplicated])),?_,by simp [hot]⟩
  intro h
  obtain ⟨g,m,_⟩ := nonzero (x:=false) h (by simp [ones])
  simp [eligible,masks,duplicated,different] at m

#print axioms obstruction
end Schedule
end Shared

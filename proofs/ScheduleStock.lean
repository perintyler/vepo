import ScheduleGreedyLaw
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

variable {ts vs' : List (X → Bool)} {g' : Group X S} {groups : List (Group X S)}

def stock (ts : List (X → Bool)) := ts.map test ++ [ones X]

theorem reserve [Nonempty X] (ts : List (X → Bool)) :
    ∃ vs, free (stock vs) ∧ covers (stock vs) (stock ts) ∧ ∀ v∈vs, v∈ts := by
  induction ts with
  | nil => exact ⟨[],full.mp constantCost,self _,fun _ h => h⟩
  | cons t ts ih =>
    obtain ⟨vs,p,l,q⟩ := ih
    by_cases e : Span (stock vs) (test t)
    · refine ⟨vs,p,?_,fun _ h => List.mem_cons_of_mem _ (q _ h)⟩
      intro f m
      rcases List.mem_cons.mp m with rfl|n
      · exact e
      exact l _ n
    refine ⟨t::vs,⟨e,p⟩,both (gs:=stock vs) (vs:=stock ts) (self [test t]) l,?_⟩
    intro f m
    rcases List.mem_cons.mp m with rfl|n
    · exact List.mem_cons_self
    exact List.mem_cons_of_mem _ (q _ n)

theorem stockSupply [Nonempty X] (groups : List (Group X S)) :
    ∃ vs, free (stock vs) ∧ (∀ b∈fields groups, rank b.2≤(stock vs).length) ∧
      ∀ v∈vs, ∃ g∈groups, v∈g.2 := by
  obtain ⟨vs,l,u,n⟩ := reserve (groups.flatMap Prod.snd)
  refine ⟨vs,l,?_,fun _ m => List.mem_flatMap.mp (n _ m)⟩
  intro b m
  apply price.mp
  refine ⟨_,chain u ?_,Nat.le_refl _⟩
  apply includeAll
  intro f r
  rcases List.mem_cons.mp m with rfl|w
  · exact List.mem_append_right _ r
  obtain ⟨g,v,rfl⟩ := List.mem_map.mp w
  rcases List.mem_cons.mp r with rfl|a
  · exact List.mem_append_right _ List.mem_cons_self
  obtain ⟨t,q,rfl⟩ := List.mem_map.mp a
  exact List.mem_append_left _ (List.mem_map_of_mem (List.mem_flatMap.mpr ⟨_,v,q⟩))

theorem atLeast [Nonempty X] (g : Group X S) : 1≤rank (localCols g) := by
  rw [← constantCost (X:=X)]
  exact monotone (includeAll (by simp [localCols]))

#print axioms stockSupply
end Schedule
end Shared

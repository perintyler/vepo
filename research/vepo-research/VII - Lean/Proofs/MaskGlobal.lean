import MaskCenter
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {ms : List (Feature S)}

theorem removeTruth (u : unital bs) (v : ¬flat fs) (h : given (withTruth bs) a fs) :
    given bs a fs := by
  simp only [flat,Classical.not_forall] at v
  obtain ⟨f,m,x,y,r⟩ := v
  have t := recoverMask (centeredField u y (h f m)) (x:=x) (by grind)
  have l := liftOnes u t
  intro g n
  have e : tensor a g=(fun z => tensor a (fun w => g w-g y) z+g y*tensor a (ones X) z) := by
    funext z;simp only [tensor,ones];grind
  rw [e]
  exact .add (centeredField u y (h _ n)) (.scale _ l)

theorem taggedCase (u : unital bs) (w : tiny X ∨ clearMasks (masks bs))
    (h : given (withTruth bs) a fs) :
    (∀ f∈fs, ∀ x, f x=0) ∨ Span (eligible (withTruth bs) fs) a := by
  by_cases l : flat fs
  · exact constantCase (truthUnit u) l h
  rcases boundary.mpr w _ rfl u _ _ (removeTruth u l h) with p|p
  · exact Or.inl p
  apply Or.inr
  apply pass _ p
  apply includeAll
  intro c m
  obtain ⟨b,n,rfl⟩ := List.mem_map.mp m
  obtain ⟨v,q⟩ := List.mem_filter.mp n
  exact List.mem_map.mpr ⟨_,List.mem_filter.mpr ⟨List.mem_cons_of_mem _ v,q⟩,rfl⟩

theorem trueSpan {f : Feature X} (h : Span [ones X] f) (x y : X) : f x=f y :=
  agrees (by simp [ones]) h

theorem rejectAugmented {x y z : X} {ls rs : List (Feature S)} (u : x≠y) (v : x≠z) (w : y≠z)
    {b : Block X S} (m : b∈withTruth (board ls a rs x y)) : ¬covers b.2 (pairTest (either x y)) := by
  rcases List.mem_cons.mp m with rfl|n
  · intro c
    have h := trueSpan (c (test (either x y)) (by simp [pairTest])) x z
    simp [test,atom,either,bit,v.symm,w.symm] at h
  exact reject u v w n

#print axioms taggedCase
end Schedule
end Shared

import ReplayRows
namespace Shared
namespace Replay
open Schedule Profiles.Linear

theorem pivot {X : Type} (x : X) {f : Feature X} {fs : List (Feature X)}
    (a : f x≠0) (b : ∀ g∈fs, g x=0) (h : free fs) : free (f::fs) := by
  refine ⟨fun p => ?_,h⟩
  obtain ⟨g,m,l⟩ := nonzero p a
  exact l (b _ m)

def columns (ts : List (State → Bool)) := ts.map Schedule.test

theorem ordinary : rank (columns tests)=4 ∧ rank (columns together)=2 := by
  constructor
  · apply (full (fs:=columns tests)).mpr
    apply pivot (false,true) (by decide) (by simp [Schedule.test];decide)
    apply pivot (false,false) (by decide) (by simp [Schedule.test];decide)
    apply pivot (true,true) (by decide) (by simp [Schedule.test];decide)
    apply pivot (true,false) (by decide) (by simp)
    trivial
  apply (full (fs:=columns together)).mpr
  apply pivot (false,true) (by decide) (by simp [Schedule.test];decide)
  apply pivot (true,false) (by decide) (by simp)
  trivial

#print axioms ordinary
end Replay
end Shared

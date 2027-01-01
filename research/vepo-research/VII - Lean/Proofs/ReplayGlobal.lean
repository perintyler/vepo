import ReplayIndividual
namespace Shared
namespace Replay
open Schedule Profiles.Linear

theorem globalRank : rank ([sharedGroup].flatMap outputs)=5 := by
  have v : valid [sharedGroup] := by simp [valid,sharedGroup,tests,all]
  have a : rich [sharedGroup] := by
    simp only [rich,sharedGroup,List.map_cons,List.map_nil]
    refine pivot false (by decide) (by simp [Schedule.test,bit]) ?_
    refine pivot true (by decide) (by simp) trivial
  have u : ones State∈columns tests := by
    have e : Schedule.test (fun x => ok x (false,false))=ones State := by
      funext x
      obtain ⟨h,b⟩ := x
      cases h <;> cases b <;> rfl
    simp only [columns,tests,all,List.map_cons,e]
    exact List.mem_cons_self
  have l : rank (localCols sharedGroup)=rank (columns tests) := by
    change rank (ones State::columns tests)=_
    exact same (includeAll (fun _ m => List.mem_cons_of_mem _ m)) (includeAll (by simp [u]))
  rw [(taggedLaw v).2.mpr a]
  simp [amount,l,ordinary.1]

theorem compare :
    (rank (columns tests),rank (columns together))=(4,2) ∧
    (rank (independentGroups.flatMap outputs),rank ([sharedGroup].flatMap outputs))=(8,5) ∧
    ((listRows patterns).eraseDups.length,(listRows common).eraseDups.length)=(42,5) := by
  rw [ordinary.1,ordinary.2,individual,globalRank,exactRows.1,exactRows.2]
  exact ⟨rfl,rfl,rfl⟩

#print axioms compare
end Replay
end Shared

import ReplayOrdinary
namespace Shared
namespace Replay
open Schedule Profiles.Linear

theorem localOne : rank (localCols (single (false,false)))=1 := by
  have e : localCols (single (false,false))=[ones State,ones State] := by
    have v : Schedule.test (fun x => ok x (false,false))=ones State := by
      funext x
      obtain ⟨h,u⟩ := x
      cases h <;> cases u <;> rfl
    simp [localCols,single,v]
  rw [e,← constantCost (X:=State)]
  exact same (includeAll (by simp)) (includeAll (by simp))

theorem localTwo {q : Query} (w : q≠(false,false)) : rank (localCols (single q))=2 := by
  apply (full (fs:=localCols (single q))).mpr
  simp only [localCols,single,List.map_cons,List.map_nil]
  refine pivot (false,true) (by decide) ?_ ?_
  · simp [Schedule.test]
    obtain ⟨j,v⟩ := q
    cases j <;> cases v <;> first | contradiction | decide
  refine pivot (true,false) ?_ (by simp) trivial
  obtain ⟨j,v⟩ := q
  cases j <;> cases v <;> decide

theorem many : rich independentGroups := by
  simp only [rich,independentGroups,single,all,List.map_cons,List.map_nil]
  apply pivot (fun _ => false) (by decide) (by simp [Schedule.test,bit])
  apply pivot (switches true false false false) (by decide) (by simp [Schedule.test];decide)
  apply pivot (switches false true false false) (by decide) (by simp [Schedule.test];decide)
  apply pivot (switches false false true false) (by decide) (by simp [Schedule.test];decide)
  refine pivot (switches false false false true) (by decide) (by simp) trivial

theorem individual : rank (independentGroups.flatMap outputs)=8 := by
  have v : valid independentGroups := by simp [valid,independentGroups,single,all]
  rw [(taggedLaw v).2.mpr many]
  simp only [amount,independentGroups,all,List.map_cons,List.map_nil,List.sum_cons,
    List.sum_nil,localOne,localTwo (q:=(false,true)) (by decide),
    localTwo (q:=(true,false)) (by decide),localTwo (q:=(true,true)) (by decide)]
  rfl

#print axioms individual
end Replay
end Shared

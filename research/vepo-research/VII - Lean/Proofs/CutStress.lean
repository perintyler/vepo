import CutOptimizer
namespace CutModel
namespace Stress

def files (t : Table) : List File := [⟨0,1,t⟩]
def cross (w : Nat) : Table := fun a b => if a && !b then w else 0
def disagree (w : Nat) : Table := fun a b => if a=b then 0 else w

theorem groupOne (t : Table) : group (files t) (0,1)=t := by
  funext a b
  simp [files,group,key,atKey]

theorem preparedOne (t : Table) (u : delta t≤0) :
    prepare (files t)=some (Flow.probe,merge (pairNet (0,1) t) ⟨0,[]⟩) := by
  have h : keys (files t)=[(0,1)] := rfl
  have k : constraints (files t)=if delta t=0 then [] else [⟨0,1,false⟩] := by
    by_cases e : delta t=0 <;> simp [constraints,h,groupOne,e,Int.not_lt.mpr u]
  have z : ∃ v, resolve (constraints (files t))=some v ∧ run v Flow.probe=Flow.probe := by
    rw [k]
    split
    · exact ⟨_,rfl,rfl⟩
    refine ⟨_,rfl,?_⟩
    funext i
    simp [run,Flow.probe,fuse,demand]
  obtain ⟨v,r,p⟩ := z
  unfold prepare
  rw [r,Option.map_some]
  change some (run v Flow.probe,assemble (switched (group (files t)) (run v Flow.probe))
    (keys (files t)))=_
  rw [p,h,assemble,assemble]
  have b : switched (group (files t)) Flow.probe (0,1)=t := by
    funext a b
    simp [switched,Flow.probe,groupOne]
  rw [b]

#print axioms preparedOne
end Stress
end CutModel

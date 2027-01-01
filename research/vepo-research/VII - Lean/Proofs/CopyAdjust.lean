import CopyMove
namespace CutModel
namespace Transport
open Allocation

def fixVolume (vs : List Nat) (es : List Lot) : Nat → Volume → Volume
  | 0,v => v
  | n+1,v =>
    let k := deficit vs es v
    if k≤0 then v
    else match (moves vs v).find? (fun u => decide (deficit vs es u<k)) with
      | none => v
      | some u => fixVolume vs es n u

theorem same (vs : List Nat) (v : Volume) : distance vs v v=0 := by
  unfold distance
  induction vs with
  | nil => rfl
  | cons i is ih => rw [mass,ih];simp [part]

theorem nearby (vs : List Nat) (v u : Volume) (a : vs.Nodup) (e : u∈moves vs v) :
    (∀ i, i∉vs → u i=v i) ∧ ∀ w, distance vs v w≤distance vs u w+1 := by
  obtain ⟨i,m,r⟩ := List.mem_flatMap.mp e
  simp only [List.mem_cons,List.not_mem_nil,or_false] at r
  have b (j : Nat) (p : j∉vs) : j≠i := by rintro rfl;exact p m
  rcases r with rfl|rfl
  · exact ⟨fun j p => by simp [debit,b j p],fun w => by rw [moved _ _ _ _ _ a m];omega⟩
  exact ⟨fun j p => by simp [debit,b j p],fun w => by rw [moved _ _ _ _ _ a m];omega⟩

theorem doneCase (vs : List Nat) (es : List Lot) (v : Volume) (a : vs.Nodup)
    (h : domain vs es) (c : ∀ i, i∉vs → v i=0) (p : deficit vs es v≤0) :
    plan es v ∧ distance vs v v=deficit vs es v := by
  obtain ⟨bs,f⟩ := (singleCut vs es v a h c).mpr (by unfold deficit at p;omega)
  have k := Allocation.decode _ _ _ f
  have b := (strongest vs (expand es) (left es v) (right es v)).2
    (fun _ => false) (fun _ => false)
  have z (ts : List Ticket) : forced (fun _ => false) (fun _ => false) ts=0 := by
    induction ts <;> simp_all only [forced,Bool.false_and,part,Bool.false_eq_true,ite_false,Int.add_zero]
  rw [slack,blank,blank,z] at b
  exact ⟨k,by rw [same];unfold deficit decideBudget at *;omega⟩

#print axioms nearby
end Transport
end CutModel

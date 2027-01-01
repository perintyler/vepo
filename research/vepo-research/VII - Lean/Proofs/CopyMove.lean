import CopyDistance
namespace CutModel
namespace Transport
open Allocation

def deficit (vs : List Nat) (es : List Lot) (v : Volume) :=
  -(decideBudget vs es v).margin

def moves (vs : List Nat) (v : Volume) :=
  vs.flatMap fun i => [debit v i 1,debit v i (-1)]

theorem different (vs : List Nat) (v w : Volume) (p : 0<distance vs v w) :
    ∃ i∈vs, v i≠w i := by
  by_cases h : ∃ i∈vs, v i≠w i
  · exact h
  have e : distance vs v w=0 := by
    clear p
    unfold distance
    induction vs with
    | nil => rfl
    | cons i is ih =>
      have d : v i=w i := Classical.byContradiction (fun x => h ⟨i,by simp,x⟩)
      have f : ¬∃ j∈is, v j≠w j := fun ⟨j,g,m⟩ => h ⟨j,by simp [g],m⟩
      simp [mass,d,part,ih f]
  omega

theorem moved (vs : List Nat) (v w : Volume) (i : Nat) (x : Int)
    (p : vs.Nodup) (e : i∈vs) :
    distance vs (debit v i x) w=distance vs v w-max (v i-w i) (w i-v i)+
      max (v i-x-w i) (w i-(v i-x)) := by
  let d := fun k => max (v k-w k) (w k-v k)
  let a := max (v i-x-w i) (w i-(v i-x))
  have f : (fun k => max (debit v i x k-w k) (w k-debit v i x k))=debit d i (d i-a) := by
    funext k
    by_cases h : k=i
    · subst k
      simp only [debit,ite_true,a,d]
      omega
    simp [debit,h,d]
  unfold distance
  rw [f,payMass _ _ _ _ _ p e]
  simp only [d,a,part,allOn,ite_true]
  omega

theorem progress (vs : List Nat) (es : List Lot) (v : Volume) (a : vs.Nodup)
    (h : domain vs es) (c : 0<deficit vs es v) :
    ∃ u∈moves vs v, deficit vs es u<deficit vs es v := by
  obtain ⟨w,p,d⟩ := nearest vs es v a h
  obtain ⟨i,m,z⟩ := different vs v w (by rwa [d])
  have y (x : Int) := lower vs es (debit v i x) w a h p
  have f (x : Int) := moved vs v w i x a m
  unfold deficit
  by_cases b : w i<v i
  · refine ⟨debit v i 1,List.mem_flatMap.mpr ⟨i,m,by simp⟩,?_⟩
    have := y 1
    have k := f 1
    omega
  refine ⟨debit v i (-1),List.mem_flatMap.mpr ⟨i,m,by simp⟩,?_⟩
  have := y (-1)
  have k := f (-1)
  omega

#print axioms progress
end Transport
end CutModel

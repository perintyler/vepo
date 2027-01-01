import CutKey
namespace CutModel
namespace Residue

abbrev tri := price (layout triangle)

theorem triLaw (x : Bits) :
    Best tri x ↔ ¬(x 0=x 1 ∧ x 1=x 2) := by
  have cost (y : Bits) : tri y=(if y 0=y 1 ∧ y 1=y 2 then 15 else 11) := by
    simp only [tri,layout,triangle,line,List.map_cons,List.map_nil,price,Pins.Lines.price]
    cases y 0 <;> cases y 1 <;> cases y 2 <;> decide
  constructor
  · intro a e
    have u := a (fun j => decide (j=0))
    rw [cost,cost,ite_eq_left e] at u
    simp at u
  intro h y
  rw [cost,cost,ite_eq_right h]
  split <;> decide

theorem spare (i j : Nat) : ∃ k, k≤2 ∧ k≠i ∧ k≠j := by
  by_cases h : 0=i ∨ 0=j
  · by_cases a : 1=i ∨ 1=j
    · exact ⟨2,by omega⟩
    exact ⟨1,by omega⟩
  exact ⟨0,by omega⟩

theorem imitate (i j : Nat) (x : Bits) :
    ∃ z, Best tri z ∧ z i=x i ∧ z j=x j := by
  by_cases h : x 0=x 1 ∧ x 1=x 2
  · obtain ⟨k,u,p,q⟩ := spare i j
    refine ⟨setAt k (!x 0) x,(triLaw _).mpr ?_,by simp [setAt,Ne.symm p],by simp [setAt,Ne.symm q]⟩
    rcases (show k=0 ∨ k=1 ∨ k=2 by omega) with rfl|rfl|rfl <;>
      simp [setAt,h.1,h.2]
  exact ⟨x,(triLaw _).mpr h,rfl,rfl⟩

theorem failure : PairKey (fun _ => True) (Best tri) (Best (price [])) ∧
    ¬Same (fun _ => True) (Best tri) (Best (price [])) := by
  constructor
  · intro i u j v _ _
    constructor
    · rintro ⟨x,_,a,b⟩
      exact ⟨x,fun _ => Int.le_refl _,a,b⟩
    rintro ⟨x,_,a,b⟩
    obtain ⟨z,h,p,q⟩ := imitate i j x
    exact ⟨z,h,p.trans a,q.trans b⟩
  intro h
  let A : Test := fun i b => i≤2 ∧ b=false
  obtain ⟨x,p,q⟩ := (h A (by simp [Over])).mpr
    ⟨fun _ => false,fun _ => Int.le_refl _,fun _ _ t => t.2.symm⟩
  exact (triLaw x).mp p (by
    have e (i : Nat) (u : i≤2) := q i false ⟨u,rfl⟩
    simp [e])

#print axioms failure
end Residue
end CutModel

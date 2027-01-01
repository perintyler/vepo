import FixedTest
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

namespace Geometry
open Duel.Data
variable {ids : Word} {T U : Winners.Table}
namespace Fixed
variable {k : Nat}

def conflict : Winners.Table := fun i j =>
  if i=j then some 0 else if j=2 then some 1 else if i=0 ∧ j=3 then some 2 else none

theorem gap : (∃ E, Faithful [0,1] 4 conflict E ∧ DAG E) ∧ ¬∃ E, Real [0,1] 4 conflict E := by
  rw [dagRealization (by simp),← checkLaw,← Width.validLaw]
  refine ⟨⟨by decide,?_⟩,by decide⟩
  intro i p j q d n e s
  simp at p q
  rcases p with rfl|rfl <;> rcases q with rfl|rfl <;> simp [conflict] at *

theorem tableSame (h : Real ids B T E) :
    Substitutable (visible ids) (input ids B T) (Rewire.row (visible ids) E) := by
  have m := necessary h.1.1 h.2
  have b : Bound (visible ids) (input ids B T) B := by
    refine ⟨h.1.1,fun i j d e => ?_⟩
    exact ⟨(dataLaw.mp e).1,(dataLaw.mp e).2.1⟩
  apply (full b (cut h.1) (unitsInput m) (units _ _)).mpr
  intro w o l c n
  clear o l
  have a : Improves (input ids B T) (Rewire.row (visible ids) E) w := by
    intro j d p
    refine ⟨j,d,?_,by unfold Before;omega⟩
    induction w generalizing d with
    | nil => exact p
    | cons x w ih =>
      obtain ⟨u,v,r,t,rfl⟩ := p
      obtain ⟨xv,z,f⟩ := dataLaw.mp r
      exact ⟨_,_,⟨xv,((h.2 x xv j z u).mp f).1⟩,ih _ t,rfl⟩
  have r : Improves (Rewire.row (visible ids) E) (input ids B T) w := by
    intro j d v
    have aux (w : Word) (n) (t : Sum (Rewire.row (visible ids) E) w j n) :
        ∃ k, Sum (input ids B T) w j k ∧ k≤n := by
      induction w generalizing n with
      | nil => exact ⟨_,t,Nat.le_refl _⟩
      | cons x w ih =>
        obtain ⟨u,q,⟨xv,s⟩,p,rfl⟩ := t
        have z := inBox h.1 s (h.1.1 x xv)
        obtain ⟨k,f,g⟩ := ih _ p
        obtain ⟨l,y⟩ := nearest s
        exact ⟨_,⟨_,_,dataLaw.mpr ⟨xv,z,(h.2 x xv j z _).mpr y⟩,f,rfl⟩,
          Nat.add_le_add (y.2 _ s) g⟩
    obtain ⟨k,f,g⟩ := aux w d v
    exact ⟨_,_,f,by unfold Before;omega⟩
  exact ⟨transfer a r,transfer r a⟩

#print axioms gap
#print axioms tableSame
end Fixed
end Geometry
end Rewire
end Envelope

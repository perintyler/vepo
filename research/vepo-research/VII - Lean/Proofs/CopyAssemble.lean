import CopyCapacity
namespace CutModel
namespace Allocation
open Copies
variable {es : List Lot} {s t v : Volume}

theorem interval (l u a b r f g x y : Int) (e : a+b≤u-l)
    (h : u+g-(l+f)≤x+y) (m : r-f≤x-a) (n : g-r≤y-b) :
    ∃ z, l+a≤z ∧ z≤u-b ∧ z+r-(l+f)≤x ∧ u+g-(z+r)≤y :=
  ⟨max (l+a) (u+g-r-y),by omega⟩

theorem assemble (e : Lot) (h : good e) (c : room (e::es) s t) (a b : Int)
    (i : 0≤a) (j : a≤supply e) (k : 0≤b) (l : b≤supply e)
    (m : between es (pay s e a b) (pay t e (supply e-b) (supply e-a)) v)
    (p : plan es v) :
    ∃ r, plan (e::es) r ∧ between (e::es) s t r := by
  have u := (space e h).2
  unfold size at u
  have f := c e.i
  have g := c e.j
  have d := m e.i
  have r := m e.j
  simp only [aggregate,pay,amount,ite_true,Ne.symm h.1,ite_false] at f g d r
  obtain ⟨x,x1,x2,x3,x4⟩ := interval _ _ _ _ _ _ _ _ _ (by omega) f d.1 d.2
  obtain ⟨y,y1,y2,y3,y4⟩ := interval _ _ _ _ _ _ _ _ _ (by omega) g r.1 r.2
  let z : Volume := fun o => amount e x y o+v o
  refine ⟨z,⟨x,y,?_,?_⟩,?_⟩
  · rw [localLaw _ _ _ h]
    have w : high e-low e-3*e.n≤supply e := by unfold supply size;omega
    omega
  · rw [show pay z e x y=v by funext o;simp only [pay,z];omega]
    exact p
  intro o
  by_cases q : o=e.i
  · subst o
    simpa only [aggregate,z,amount,ite_true] using And.intro x3 x4
  by_cases q' : o=e.j
  · subst o
    simpa only [aggregate,z,amount,q,ite_true,ite_false] using And.intro y3 y4
  simpa [aggregate,z,amount,pay,q,q'] using m o

#print axioms assemble
end Allocation
end CutModel

import CopyAllocation
namespace CutModel
namespace Allocation
open Copies
variable {es : List Lot} {s t v : Volume}

def between (es : List Lot) (s t v : Volume) :=
  ∀ i, v i-aggregate low es i≤s i ∧ aggregate high es i-v i≤t i

def room (es : List Lot) (s t : Volume) :=
  ∀ i, aggregate high es i-aggregate low es i≤s i+t i

theorem forward (p : plan es v) (h : ∀ e∈es, good e) (w : between es s t v) :
    route es s t := by
  induction es generalizing s t v with
  | nil =>
    intro i
    specialize p i
    specialize w i
    simp only [aggregate] at w
    omega
  | cons e es ih =>
    obtain ⟨x,y,f,r⟩ := p
    obtain ⟨a,b,i,j,k,l,m,n,o,u⟩ := send _ _ _ (h e (by simp)) f
    refine ⟨a,b,i,j,k,l,ih r (fun _ d => h _ (by simp [d])) ?_⟩
    intro z
    specialize w z
    simp only [aggregate,pay,amount] at w ⊢
    by_cases p : z=e.i <;> by_cases q : z=e.j <;> simp only [p,q,ite_true,ite_false] at w ⊢ <;> omega

theorem remaining (e : Lot) (h : good e) (w : room (e::es) s t)
    (a b : Int) (i : 0≤a) (j : a≤supply e) (k : 0≤b) (l : b≤supply e) :
    room es (pay s e a b) (pay t e (supply e-b) (supply e-a)) := by
  have r := (space e h).2
  unfold size at r
  intro z
  specialize w z
  simp only [aggregate,pay,amount] at w ⊢
  by_cases p : z=e.i <;> by_cases q : z=e.j <;> simp only [p,q,ite_true,ite_false] at w ⊢ <;> omega

#print axioms forward
end Allocation
end CutModel

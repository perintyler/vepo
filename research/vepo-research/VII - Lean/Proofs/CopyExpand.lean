import CopyMargin
namespace CutModel
namespace Transport
open Allocation

def expand : List Lot → List Ticket
  | [] => []
  | e::es => ⟨e.i,e.j,(supply e).toNat⟩::⟨e.j,e.i,(supply e).toNat⟩::expand es

theorem combineLeft (e : Lot) (h : good e) (s : Volume) (a b : Int) :
    debit (debit s e.i a) e.j b=pay s e a b := by
  funext k
  by_cases x : k=e.i
  · subst k
    simp [debit,pay,amount,h.1]
  by_cases y : k=e.j <;> simp [debit,pay,amount,x,y,Ne.symm h.1]

theorem combineRight (e : Lot) (h : good e) (s : Volume) (a b : Int) :
    debit (debit s e.j b) e.i a=pay s e a b := by
  funext k
  by_cases x : k=e.i
  · subst k
    simp [debit,pay,amount,h.1]
  by_cases y : k=e.j <;> simp [debit,pay,amount,x,y,Ne.symm h.1]

theorem expandLaw (es : List Lot) (s t : Volume) (h : ∀ e∈es, good e) :
    split (expand es) s t ↔ route es s t := by
  induction es generalizing s t with
  | nil => rfl
  | cons e es ih =>
    have g := h e (by simp)
    have u := space e g
    have k := fun s t => ih s t (fun _ m => h _ (by simp [m]))
    simp only [expand,split,route,Int.toNat_of_nonneg u.1,k,combineLeft e g,combineRight e g]
    constructor
    · rintro ⟨a,i,j,b,l,m,p⟩
      exact ⟨a,b,i,j,l,m,p⟩
    rintro ⟨a,b,i,j,l,m,p⟩
    exact ⟨a,i,j,b,l,m,p⟩

#print axioms expandLaw
end Transport
end CutModel

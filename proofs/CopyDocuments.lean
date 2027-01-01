import CopyTransport
namespace CutModel
namespace Allocation
open Copies Records

def documents : List Lot → Volume → List (List Word) → Prop
  | [],v,[] => ∀ i, v i=0
  | e::es,v,ts::us => ts.length=e.n ∧ ∃ x y,
    Copies.total ts=vector x y e.w ∧ documents es (pay v e x y) us
  | _,_,_ => False

theorem decode (es : List Lot) (v : Volume) (bs : List (List Word)) (p : documents es v bs) :
    plan es v := by
  induction es generalizing v bs with
  | nil =>
    cases bs with
    | nil => exact p
    | cons => cases p
  | cons e es ih =>
    cases bs with
    | nil => cases p
    | cons ts us =>
      obtain ⟨a,x,y,c,d⟩ := p
      have m := (exactCopies e.n x y e.w).mp ⟨ts,a,c⟩
      exact ⟨x,y,(minimal ..).mpr m,ih _ _ d⟩

theorem writeFiles (es : List Lot) (v : Volume) (p : plan es v) :
    ∃ bs, documents es v bs ∧ ∀ ts∈bs, ∀ t∈ts, t.length≤8 := by
  induction es generalizing v with
  | nil => exact ⟨[],p,by simp⟩
  | cons e es ih =>
    obtain ⟨x,y,h,d⟩ := p
    obtain ⟨us,q,r⟩ := ih _ d
    obtain ⟨a,b,c⟩ := made _ _ _ _ h
    refine ⟨_::us,⟨a,x,y,c,q⟩,?_⟩
    intro ts f
    rcases List.mem_cons.mp f with rfl|g
    · exact b
    exact r ts g

theorem documentLaw (es : List Lot) (v : Volume) (h : ∀ e∈es, good e) :
    (∃ bs, documents es v bs) ↔ route es (left es v) (right es v) := by
  rw [← transport h]
  constructor
  · rintro ⟨bs,p⟩
    exact decode _ _ _ p
  intro p
  obtain ⟨bs,a,_⟩ := writeFiles es v p
  exact ⟨bs,a⟩

#print axioms documentLaw
end Allocation
end CutModel

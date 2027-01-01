import CopyOptions
namespace CutModel
namespace Transport
open Allocation Records Copies

def generate (vs : List Nat) : List Lot → Volume → List (List Word)
  | [],_ => []
  | e::es,v =>
    match (options e.n).find? (accepts vs e es v) with
    | none => []
    | some p => make e.n p.1 p.2 e.w::generate vs es (pay v e p.1 p.2)

def compact (bs : List (List Word)) := ∀ ts∈bs, ∀ t∈ts, t.length≤8

theorem generateLaw (vs : List Nat) (es : List Lot) (v : Volume)
    (a : vs.Nodup) (h : domain vs es) (c : ∀ i, i∉vs → v i=0) (p : plan es v) :
    documents es v (generate vs es v) ∧ compact (generate vs es v) := by
  induction es generalizing v with
  | nil => exact ⟨p,by simp [compact,generate]⟩
  | cons e es ih =>
    rw [generate]
    cases f : (options e.n).find? (accepts vs e es v) with
    | none =>
      obtain ⟨x,y,t,r⟩ := p
      exact False.elim (List.find?_eq_none.mp f (x,y) (present _ _ _ _ t)
        ((acceptsLaw _ _ _ _ _ _ a h c).mpr ⟨t,r⟩))
    | some pair =>
      obtain ⟨x,y⟩ := pair
      obtain ⟨t,r⟩ := (acceptsLaw _ _ _ _ x y a h c).mp (List.find?_some f)
      have d := unchanged _ _ _ (h e (by simp)).2 c x y
      obtain ⟨m,u⟩ := ih _ (fun _ g => h _ (by simp [g])) d r
      obtain ⟨b,j,g⟩ := made _ _ _ _ t
      simp only
      refine ⟨⟨b,x,y,g,m⟩,?_⟩
      intro ts o
      rcases List.mem_cons.mp o with rfl|s
      · exact j
      exact u _ s

#print axioms generateLaw
end Transport
end CutModel

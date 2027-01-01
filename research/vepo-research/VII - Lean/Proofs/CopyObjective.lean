import CopySynthesis
namespace CutModel
namespace Transport
open Allocation Records

theorem objectiveLaw (vs : List Nat) (es : List Lot) (v : Volume)
    (bs : List (List Word)) (a : vs.Nodup) (h : domain vs es)
    (p : documents es v bs) (x : Bits) :
    objective x es bs=objective Flow.probe es bs+2*(mass v x vs-coupling x es) := by
  induction es generalizing v bs with
  | nil =>
    cases bs with
    | cons => cases p
    | nil =>
      have t : mass v x vs=0 := by
        clear a h
        induction vs with
        | nil => rfl
        | cons i is ih => rw [mass,p i,ih];simp [part]
      rw [t]
      rfl
  | cons e es ih =>
    cases bs with
    | nil => cases p
    | cons ts us =>
      obtain ⟨_,u,r,z,w⟩ := p
      obtain ⟨g,b,c⟩ := h e (by simp)
      have q := ih _ _ (fun _ m => h _ (by simp [m])) w
      rw [← combineLeft e g,payMass _ _ _ _ _ a c,payMass _ _ _ _ _ a b] at q
      rw [objective,objective,coupling,localPrice _ _ _ _ z]
      unfold Flow.probe at *
      omega

theorem exactPrice (vs : List Nat) (es : List Lot) (v : Volume) (a : vs.Nodup)
    (h : domain vs es) (c : ∀ i, i∉vs → v i=0)
    (p : 0≤(decideBudget vs es v).margin) :
    let bs := generate vs es v
    documents es v bs ∧ compact bs ∧
      ∀ x, objective x es bs=objective Flow.probe es bs+2*(mass v x vs-coupling x es) := by
  obtain ⟨ts,z⟩ := (singleCut _ _ _ a h c).mpr p
  obtain ⟨b,d⟩ := generateLaw _ _ _ a h c (Allocation.decode _ _ _ z)
  exact ⟨b,d,objectiveLaw _ _ _ _ a h b⟩

#print axioms objectiveLaw
#print axioms exactPrice
end Transport
end CutModel

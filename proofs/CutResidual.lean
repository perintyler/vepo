import CutWeights
namespace CutModel
namespace Residue
open Flow

abbrev RegionSet := Pin → Prop

def Closed (es : Edges) (U : RegionSet) :=
  ∀ e∈es, 0<e.w → U e.a → U e.b

inductive Path (es : Edges) (p : Pin) : Pin → Prop
  | refl : Path es p p
  | step {e : Arc} : e∈es → 0<e.w → Path es p e.a → Path es p e.b

def MinimumCut (g : Net) (x h : Bits) := ∀ y k, value g x h≤value g y k
def remainder (g : Net) := (solve g.arcs).rest
def high (x h : Bits) : RegionSet := fun p => side x h p=true

theorem free (es : Edges) (x h : Bits) : cost x h es=0 ↔ Closed es (high x h) := by
  induction es with
  | nil => simp [cost,Closed]
  | cons e es ih =>
    have z := nonneg es x h
    have a : Closed (e::es) (high x h) ↔
        (0<e.w → high x h e.a → high x h e.b) ∧ Closed es (high x h) := by
      simp [Closed]
    rw [a,← ih,cost]
    unfold high fee
    cases side x h e.a <;> cases side x h e.b <;> simp <;> omega

theorem residual (g : Net) (x h : Bits) :
    MinimumCut g x h ↔ Closed (remainder g) (high x h) := by
  rw [← free,remainder]
  obtain ⟨p,q⟩ := invariant g.arcs
  have a := q (solve g.arcs).x (solve g.arcs).h
  have b := q x h
  constructor
  · intro m
    have u := m (solve g.arcs).x (solve g.arcs).h
    have := nonneg (solve g.arcs).rest x h
    unfold value at u
    omega
  intro z y k
  have := nonneg (solve g.arcs).rest y k
  specialize q y k
  unfold value
  omega

theorem follow {es : Edges} {p q : Pin} {U : RegionSet} (a : Closed es U)
    (r : Path es p q) (u : U p) : U q := by
  induction r with
  | refl => exact u
  | step h t _ ih => exact a _ h t ih

#print axioms residual
end Residue
end CutModel

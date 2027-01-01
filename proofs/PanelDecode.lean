import PanelSharp
namespace Envelope
namespace Panel
open AuditWalk WalkLayers Conformance EmitGraph
variable {es gs us : Edges} {ids w : Word} {x y z n c B : Nat} {r : Test} {pop : List Edges}

abbrev World (pop : List Edges) := {es // es∈pop}
abbrev Request (pop : List Edges) (ids : Word) := Ballot.Stable (visible ids) (ceiling pop ids)
abbrev Rule (pop : List Edges) (ids : Word) := Ballot.Policy (visible ids) (ceiling pop ids)
abbrev Tags (pop : List Edges) (ids : Word) (D : Type) := Request pop ids → Shared.Status D

variable {D : Type}
    (p : World pop → Rule pop ids) (tag : World pop → Tags pop ids D)

def code (u : World pop) := (tag u,key (select ids pop) u.val)

def response (u : World pop) (q : Request pop ids) :=
  Shared.emit (tag u q) (Ballot.sees (p u) (expose ids u.val) q.val)

def readBack (t : Tags pop ids D × List Bool) (q : Request pop ids) :=
  let es := (pop.find? fun g => key (select ids pop) g == t.2).getD []
  Shared.emit (t.1 q) (Ballot.sees (Ballot.lead _ _) (expose ids es) q.val)

theorem decode (u : World pop) (q : Request pop ids) :
    readBack (code tag u) q=response p tag u q := by
  unfold readBack code response
  simp only
  cases e : pop.find? (fun g => key (select ids pop) g == key (select ids pop) u.val) with
  | none =>
    exact False.elim (List.find?_eq_none.mp e _ u.property (beq_self_eq_true _))
  | some g =>
    have m := List.mem_of_find?_eq_some e
    have t := List.find?_some e
    have d := (exactKey selected m u.property).mp (eq_of_beq t)
    exact congrArg (Shared.emit (tag u q)) (propext
      ((Ballot.stableLaw (domain m) (domain u.property) (Ballot.lead _ _) (p u) 0).mpr
        d q (fun _ _ => Nat.zero_le _)))

def Realizes (pop : List Edges) (ids : Word) (r : Test) (q : Request pop ids) :=
  ∀ u : World pop, ∀ f : Rule pop ids, Ballot.sees f (expose ids u.val) q.val ↔ bit u.val r=true

theorem late (m : r∈select ids pop) (T : Nat) :
    ∃ q : Request pop ids, Ballot.Later T q ∧ Realizes pop ids r q := by
  have o := selected.1 r m
  have v := validTest o
  obtain ⟨q,l,_,_,_,d⟩ := implement o T
  refine ⟨q,fun i a => Nat.le_trans (Nat.le_add_left T _) (l i a),?_⟩
  intro u f
  rw [d _ (domain u.property) f,bitLaw v.1,and_iff_left v.2]

#print axioms decode
#print axioms late
end Panel
end Envelope

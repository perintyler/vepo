import PanelDecode
namespace Envelope
namespace Panel
open AuditWalk WalkLayers Conformance EmitGraph
variable {es gs us : Edges} {ids w : Word} {x y z n c B : Nat} {r : Test} {pop : List Edges}

variable {D Err : Type}
    (p : World pop → Rule pop ids) (tag : World pop → Tags pop ids D)

def Available (u : World pop) :=
  ∀ r∈select ids pop, ∃ q, Realizes pop ids r q ∧ tag u q=.ready

theorem fromLate (u : World pop)
    (d : ∃ T, ∀ q, Ballot.Later T q → tag u q=.ready) : Available tag u := by
  obtain ⟨T,g⟩ := d
  intro r m
  obtain ⟨q,l,t⟩ := late m T
  exact ⟨q,t,g q l⟩

theorem schedules (u v : World pop) (e : Vepo.Agree (response p tag) u v) :
    tag u=tag v := by
  funext q
  have z := e q
  unfold response at z
  cases a : tag u q <;> cases b : tag v q <;> simp [Shared.emit,a,b] at z <;> simp_all

theorem complete (u v : World pop) (d : Available tag u) :
    Vepo.Agree (response p tag) u v ↔ code tag u=code tag v := by
  constructor
  · intro e
    have a := schedules p tag u v e
    apply Prod.ext a
    apply List.map_congr_left
    intro r m
    obtain ⟨q,t,y⟩ := d _ m
    have z := e q
    unfold response at z
    rw [←a,y] at z
    rw [Bool.eq_iff_iff,←t u (p u),←t v (p v)]
    exact Iff.of_eq (Shared.Answer.verdict.inj z)
  exact Vepo.share_sound _ _ _ (decode p tag)

open Cache

theorem reuse {src : Cap (World pop)} {dst : Cap (Tags pop ids D × List Bool)}
    (slots : src.entries ≤ dst.entries) (bytes : src.bytes ≤ dst.bytes)
    (size : ∀ a, dst.weight (code tag a) ≤ src.weight a)
    (trace : List (Event (World pop) Err)) (ok : Plan src [] trace) :
    Plan dst [] (trace.map (encode (code tag))) ∧
    ∀ q, (trace.map (encode (code tag))).map (value readBack q) =
      trace.map (value (response p tag) q) :=
  ⟨simulate slots bytes size ok,fun q => Cache.replay _ _ (decode p tag) q trace⟩

#print axioms fromLate
#print axioms complete
#print axioms reuse
end Panel
end Envelope

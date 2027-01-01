import RangeDecision
namespace Envelope
namespace Interval
open AuditWalk
variable {lo mid hi : Edges} {D : Labels} {x y z a b c n m k : Nat} {ids w : Word}

abbrev World (lo hi : Edges) := {e : Edges // Between lo hi e}
abbrev Request (ids : Word) (f : Book) := Ballot.Stable (visible ids) (cut ids f f)
abbrev Policy (ids : Word) (f : Book) := Ballot.Policy (visible ids) (cut ids f f)
abbrev Schedule (ids : Word) (f : Book) (D : Type) := Request ids f → Shared.Status D

variable {f : Book} {Err : Type} {D : Type}
    (p : World lo hi → Policy ids f)
    (tag : World lo hi → Schedule ids f D)

def response (u : World lo hi) (q : Request ids f) :=
  Shared.emit (tag u q) (Ballot.sees (p u) (expose ids u.val) q.val)

def decode (hi : Edges) (t : Schedule ids f D) (q : Request ids f) :=
  Shared.emit (t q) (Ballot.sees (Ballot.lead _ _) (expose ids hi) q.val)

theorem bits (ok : oneBook lo hi ids f=some true) (u : World lo hi) (q : Request ids f) :
    Ballot.sees (Ballot.lead _ _) (expose ids hi) q.val ↔
      Ballot.sees (p u) (expose ids u.val) q.val := by
  obtain ⟨a,b,c⟩ := oneLaw.mp ok
  have h : Bound (visible ids) (expose ids hi) (cut ids f f) := bounded b (.inl rfl)
  exact (Ballot.stableLaw h (subBound h u.property.2) _ (p u) 0).mpr
    (c hi u.val ⟨a,fun _ e => e⟩ u.property) q (fun _ _ => Nat.zero_le _)

theorem exactness (ok : oneBook lo hi ids f=some true)
    (u : World lo hi) (q : Request ids f) :
    decode hi (tag u) q = response p tag u q :=
  congrArg (Shared.emit (tag u q)) (propext (bits p ok u q))

theorem tags {u v : World lo hi} (e : Vepo.Agree (response p tag) u v) : tag u=tag v := by
  funext q
  have z := e q
  unfold response at z
  cases a : tag u q <;> cases b : tag v q <;> simp [Shared.emit,a,b] at z <;> simp_all

theorem completeKey (ok : oneBook lo hi ids f=some true) (u v : World lo hi) :
    Vepo.Agree (response p tag) u v ↔ tag u=tag v :=
  ⟨tags p tag,Vepo.share_sound _ _ _ (exactness p tag ok)⟩

#print axioms completeKey
end Interval
end Envelope

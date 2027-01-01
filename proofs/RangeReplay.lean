import RangeTags
namespace Envelope
namespace Interval
open AuditWalk
variable {lo mid hi : Edges} {D : Labels} {x y z a b c n m k : Nat} {ids w : Word}

open Cache
variable {f : Book} {Err D : Type}
    (p : World lo hi → Policy ids f)
    (tag : World lo hi → Schedule ids f D)

def bottom (a : lo ⊆ hi) : World lo hi := ⟨lo,fun _ e => e,a⟩
def top (a : lo ⊆ hi) : World lo hi := ⟨hi,a,fun _ e => e⟩

theorem endpoints (a : lo ⊆ hi) (h : Checked hi ids f)
    (d : ∃ T, ∀ q, Ballot.Later T q → tag (bottom a) q=.ready) :
    Vepo.Agree (response p tag) (bottom a) (top a) ↔
      oneBook lo hi ids f=some true ∧ tag (bottom a)=tag (top a) := by
  constructor
  · intro e
    have t := tags p tag e
    obtain ⟨T,u⟩ := d
    have v : Bound (visible ids) (expose ids hi) (cut ids f f) := bounded h (.inl rfl)
    refine ⟨oneLaw.mpr ⟨a,h,(interval a).mpr ?_⟩,t⟩
    apply (Ballot.stableLaw (subBound v a) v (p (bottom a)) (p (top a)) T).mp
    intro q l
    have r := e q
    unfold response at r
    rw [←t,u q l] at r
    exact Iff.of_eq (Shared.Answer.verdict.inj r)
  exact fun e => (completeKey p tag e.1 _ _).mpr e.2

theorem constant (a : lo ⊆ hi) (h : Checked hi ids f)
    (d : ∃ T, ∀ q, Ballot.Later T q → tag (bottom a) q=.ready) :
    (∀ u v, Vepo.Agree (response p tag) u v) ↔
      oneBook lo hi ids f=some true ∧ ∀ u v, tag u=tag v :=
  ⟨fun e => ⟨((endpoints p tag a h d).mp (e _ _)).1,fun u v => tags p tag (e u v)⟩,
    fun e u v => (completeKey p tag e.1 u v).mpr (e.2 u v)⟩

theorem reuse (ok : oneBook lo hi ids f=some true)
    {src : Cap (World lo hi)} {dst : Cap (Schedule ids f D)}
    (slots : src.entries ≤ dst.entries) (bytes : src.bytes ≤ dst.bytes)
    (size : ∀ a, dst.weight (tag a) ≤ src.weight a)
    (trace : List (Event (World lo hi) Err)) (legal : Plan src [] trace) :
    Plan dst [] (trace.map (encode tag)) ∧
    ∀ q, (trace.map (encode tag)).map (value (decode hi) q) =
      trace.map (value (response p tag) q) :=
  ⟨simulate slots bytes size legal,fun q => Cache.replay _ _ (exactness p tag ok) q trace⟩

#print axioms constant
#print axioms reuse
end Interval
end Envelope

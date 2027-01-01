import BallotSensitive
namespace Envelope
namespace Ballot
open Prune Leaves Attached Routed
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

variable {p t : Policy I B}
abbrev Stable (I : Nat → Prop) (B : Nat) := {q : Valid I B // Neutral q}

def Later (T : Nat) (q : Stable I B) := Late T q.val.val.extension

theorem stableLaw (h : Bound I H B) (g : Bound I G B) (p t : Policy I B) (T : Nat) :
    (∀ q : Stable I B, Later T q → (sees p H q.val ↔ sees t G q.val)) ↔ Pure I H G := by
  constructor
  · intro v
    have e : Enough (fun q : Valid I B => Neutral q ∧ Late T q.val.extension) :=
      ⟨T,fun _ u l => ⟨u,l⟩⟩
    exact reconstruct (p:=p) (t:=t) h g e (fun q a => v ⟨q,a.1⟩ a.2)
  intro e q _
  exact ((common h g p).mpr e q.val).trans (q.property G g p t)

theorem correction (h : Bound I H B) (g : Bound I G B) {U : Nat}
    {report : Stable I B → Prop}
    (a : ∀ q, Later T q → (sees p H q.val ↔ report q))
    (b : ∀ q, Later U q → (sees t G q.val ↔ report q)) : Pure I H G := by
  apply (stableLaw h g p t (T+U)).mp
  intro q l
  exact (a q (fun i f => Nat.le_trans (by omega) (l i f))).trans
    (b q (fun i f => Nat.le_trans (by omega) (l i f))).symm

theorem extremes (q : Valid I B) :
    Neutral q ↔ ∀ J, Bound I J B → (sees (lead I B) J q → sees (trail I B) J q) := by
  constructor
  · exact fun d J h => (d J h _ _).mp
  intro d J h
  have step : ∀ p t : Policy I B, sees p J q → sees t J q := by
    intro p t y
    obtain ⟨n,u,_⟩ := (factor q.val.small).mp y
    have v := d J h ((factor q.val.small).mpr ⟨n,u,fun i l _ =>
      Nat.le_trans (Nat.le_of_lt q.val.small) l⟩)
    obtain ⟨m,b,z⟩ := (factor q.val.small).mp v
    exact (factor q.val.small).mpr ⟨m,b,fun i l a =>
      False.elim (Nat.not_lt_of_ge l (z i l a).1)⟩
  exact fun p t => ⟨step p t,step t p⟩

#print axioms stableLaw
#print axioms extremes
end Ballot
end Envelope

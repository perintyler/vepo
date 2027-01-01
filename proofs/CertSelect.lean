import CertRaw
namespace Envelope
namespace HistoryCertificate
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion HistoryArtifact HistoryProbe
variable {o : Origin} {p : HistoryArtifact.Packet} {r : Probe}
variable {on detour : Bool}

def projected (S : List Word) (f : Word → HistoryArtifact.Packet) (v : Word) : Option Bundle :=
  (locate S v).map fun o => (f v,unary (f v).bound o)

theorem projectedLaw (t : Targets k (listed S) v) (f : Word → HistoryArtifact.Packet)
    (h : ∀ o, HistoryReplay.Valid S v o → Replay n (f v) (unary (f v).bound o)) :
    Extends n S (projected S f v) (some (f v)) := by
  obtain ⟨o,e⟩ := HistoryReplay.complete t
  have l := HistoryReplay.sound e
  rw [projected,e,Option.map_some]
  exact one ⟨l.1,h o l,Nat.le_trans (Nat.le_of_eq (count l)) (Nat.le_add_right _ _)⟩

def run (m n : Nat) (T S : List Word) : Option Bundle :=
  if m=0 then
    if n=0 then zero T S
    else if n=1 then
      ((HistoryBudget.holes T (HistorySolver.project (span S) S)).minOn? width).bind
        (projected S bridge)
    else basic true S
  else if n=0 then old T S
  else if m=1 ∧ 2≤n then basic true S
  else (narrowest T S).bind (projected S HistoryArtifact.ordinary)

theorem correct : Extends n S (run m n T S) (HistoryArtifact.run m n T S) := by
  unfold run HistoryArtifact.run
  split
  · split
    · next l => subst n;exact zeroLaw
    split
    · next l =>
      apply select
      intro w a
      have q := HistorySolver.member (HistoryBudget.holesLaw.mp (List.minOn?_mem a)).1
      exact projectedLaw q bridge (fun _ h => bridgeLine h q.1 (by omega))
    exact basicLaw (by omega)
  split
  · next l => subst n;exact oldLaw
  split
  · exact basicLaw (by omega)
  apply select
  intro w a
  have q := (gapLaw.mp (List.minOn?_mem a)).2.1
  exact projectedLaw q HistoryArtifact.ordinary (fun _ h => ordinaryLine h q.1 (by omega))

#print axioms projectedLaw
#print axioms correct
end HistoryCertificate
end Envelope

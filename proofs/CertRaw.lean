import CertBundle
namespace Envelope
namespace HistoryCertificate
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion HistoryArtifact HistoryProbe
variable {o : Origin} {p : HistoryArtifact.Packet} {r : Probe}
variable {on detour : Bool}

theorem rawGood (x : w∈S) (a : Replay n p (original w)) : Good n S p (original w) :=
  ⟨x,a,Nat.zero_le _⟩

def zero (T S : List Word) : Option Bundle :=
  if HistoryOld.active T then
    ((HistoryBudget.holes T S).minOn? width).map fun w => (bridge w,original w)
  else basic false S

theorem zeroLaw : Extends 0 S (zero T S) (HistoryArtifact.zero T S) := by
  unfold zero HistoryArtifact.zero
  split
  · unfold HistoryArtifact.select
    cases a : (HistoryBudget.holes T S).minOn? width with
    | none => exact absentCase _ _
    | some w =>
      obtain ⟨p,m,_⟩ := HistoryBudget.holesLaw.mp (List.minOn?_mem a)
      exact one (rawGood p (bridgeOld m))
  exact basicLaw (by simp)

def old (T S : List Word) : Option Bundle :=
  (HistoryOld.diagnose T S).map fun r =>
    if r.1 then (plain false,padded r.2) else (HistoryArtifact.ordinary r.2,original r.2)

theorem oldLaw : Extends 0 S (old T S) (HistoryArtifact.old T S) := by
  unfold old HistoryArtifact.old
  cases q : HistoryOld.diagnose T S with
  | none => exact absentCase _ _
  | some a =>
    obtain ⟨t,w⟩ := a
    obtain ⟨p,m,_⟩ := HistoryOld.reason q
    cases t
    · exact one (rawGood p (ordinaryOld m))
    exact one (paddedGood p m)

#print axioms rawGood
#print axioms zeroLaw
#print axioms oldLaw
end HistoryCertificate
end Envelope

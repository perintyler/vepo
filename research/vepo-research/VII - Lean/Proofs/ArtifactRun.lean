import ArtifactRefine
namespace Envelope
namespace HistoryArtifact
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryDeletion
variable {on detour : Bool}

def old (T S : List Word) := (HistoryOld.diagnose T S).map fun r =>
  if r.1 then plain false else ordinary r.2

theorem oldLaw : Refines m 0 T S (old T S) (HistoryBudget.old T S) := by
  unfold old HistoryBudget.old Refines
  constructor
  · cases HistoryOld.diagnose T S with
    | none => rfl
    | some r =>
      obtain ⟨b,w⟩ := r
      cases b <;> rfl
  intro p h
  obtain ⟨r,q,rfl⟩ := Option.map_eq_some_iff.mp h
  unfold HistoryOld.diagnose at q
  split at q
  · obtain ⟨w,t,rfl⟩ := Option.map_eq_some_iff.mp q
    exact rawGap (List.minOn?_mem t)
  next e =>
    obtain ⟨w,t,rfl⟩ := Option.map_eq_some_iff.mp q
    exact inactive (fun z => e (HistoryOld.activeLaw.mpr z))
      ⟨w,List.mem_of_find?_eq_some t,mixedEq.mp (List.find?_some t)⟩

def run (m n : Nat) (T S : List Word) : Option Packet :=
  if m=0 then
    if n=0 then zero T S
    else if n=1 then select bridge (HistoryBudget.holes T (HistorySolver.project (span S) S))
    else basic true S
  else if n=0 then old T S
  else if m=1 ∧ 2≤n then basic true S
  else select ordinary (gaps T S)

theorem correct : Refines m n T S (run m n T S) (HistoryBudget.cutoff m n T S) := by
  unfold run HistoryBudget.cutoff
  split
  · next b =>
      subst m
      split
      · next e => subst n;exact zeroLaw
      split
      · next e =>
          subst n
          exact choose bridge (fun _ => rfl) (fun _ h => directImage h)
      exact basicLaw true (unequal (by omega) (by omega))
  split
  · next e => subst n;exact oldLaw
  split
  · exact basicLaw true (unequal (by omega) (by omega))
  exact choose ordinary (fun _ => rfl) (fun _ h => imageGap (by omega) h)

#print axioms oldLaw
#print axioms correct
end HistoryArtifact
end Envelope

import FrontierPanel
namespace Envelope
namespace HistoryFrontierTags
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents HistoryReference HistoryPeak HistoryTerminal HistoryFrontier Joint Shared
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {Y Z Err : Type} {a g j : Joint.History I B}
variable (P : Panel I B X Y Z)

def ActiveAt (x : X) := ∃ y, P.status P.base y=.ready ∧ P.group y x

def Marks (a : Joint.History I B) := ∀ x, ActiveAt P x → passes P a x

def Tags (a : Joint.History I B) := P.status P.base=P.status a

def SameKey (a : Joint.History I B) :=
  Joint.code (contract P) P.base=Joint.code (contract P) a

theorem keyLaw : SameKey P a ↔ Tags P a ∧ Marks P a := by
  change (P.status P.base,Key (Active P.group (P.status P.base)) (passes P P.base))=
    (P.status a,Key (Active P.group (P.status a)) (passes P a)) ↔ _
  rw [Prod.mk.injEq]
  constructor
  · rintro ⟨t,k⟩
    rw [← t] at k
    refine ⟨t,?_⟩
    rintro x ⟨y,o,b⟩
    exact (Shared.complete.mpr k _ ⟨y,o,rfl⟩).mp (fun i _ => allPass P i) x b
  rintro ⟨t,v⟩
  refine ⟨t,?_⟩
  unfold Tags at t
  rw [← t]
  apply Shared.complete.mp
  rintro _ ⟨y,o,rfl⟩
  exact ⟨fun _ x e => v x ⟨y,o,e⟩,fun _ x _ => allPass P x⟩

theorem answerLaw :
    Vepo.Agree (Joint.observe (contract P)) P.base a ↔ Tags P a ∧ Marks P a :=
  (Joint.minimalCode (contract P) P.base a).trans (keyLaw P)

#print axioms keyLaw
#print axioms answerLaw
end HistoryFrontierTags
end Envelope

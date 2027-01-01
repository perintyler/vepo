import TerminalPatch
namespace Envelope
namespace HistoryTerminal
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents HistoryReference HistoryPeak
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

abbrev Cut := Nat × Nat × Nat

def Sees (A : Nat → Nat → Prop) (q : Cut) (a b : Nat) :=
  ¬ Fast A q.1 q.2.1 q.2.2 ∧ Via A q.1 q.2.1 q.2.2 a b

def Reads (I : Nat → Prop) (B : Nat) (A : Nat → Nat → Prop) (q : Cut) :=
  Probe (row I A) B q.1 q.2.1 q.2.1 (HistoryPairRead.length q.1 q.2.1 q.2.2)

def OK (I : Nat → Prop) (B : Nat) (qs : List Cut) (A : Nat → Nat → Prop) :=
  Box I A B ∧ DAG A ∧ Closed I A ∧
    ∀ q∈qs, I q.1 ∧ I q.2.1 ∧ q.1≠q.2.1 ∧ Sink A q.2.1

def Match (I : Nat → Prop) (B : Nat) (qs : List Cut) (A D : Nat → Nat → Prop) :=
  ∀ q∈qs, Reads I B A q ↔ Reads I B D q

variable {qs : List Cut}

theorem observe {q : Cut} (h : OK I B qs A) (s : q∈qs) :
    Reads I B A q ↔ Fast A q.1 q.2.1 q.2.2 := by
  obtain ⟨x,y,z,t⟩ := h.2.2.2 q s
  exact probe h.1 x y z t

theorem localLaw (h : OK I B qs A) (d : OK I B qs (insertEdge A a b)) :
    ¬ Match I B qs A (insertEdge A a b) ↔ ∃ q∈qs, Sees A q a b := by
  constructor
  · intro m
    apply Classical.byContradiction
    intro e
    apply m
    intro q t
    rw [observe h t,observe d t,patch]
    refine ⟨Or.inl,fun z => ?_⟩
    rcases z with z|z
    · exact z
    exact Classical.byContradiction (fun l => e ⟨q,t,l,z⟩)
  rintro ⟨q,t,n,v⟩ m
  have u := m _ t
  rw [observe h t,observe d t,patch] at u
  exact n (u.mpr (.inr v))

#print axioms observe
#print axioms localLaw
end HistoryTerminal
end Envelope

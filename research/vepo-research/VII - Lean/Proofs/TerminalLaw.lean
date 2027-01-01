import TerminalCover
namespace Envelope
namespace HistoryTerminal
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents HistoryReference HistoryPeak
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {qs : List Cut} {W : (Nat → Nat → Prop) → Prop}

def New (I : Nat → Prop) (A D : Nat → Nat → Prop) (a b : Nat) :=
  I a ∧ I b ∧ ¬ A a b ∧ D a b

theorem same (h : OK I B qs A) (d : OK I B qs D) (l : ∀ x y, A x y → D x y) :
    Substitutable I (row I A) (row I D) ↔ ∀ a b, ¬ New I A D a b := by
  rw [fullKey h.1 d.1 h.2.1 d.2.1 h.2.2.1 d.2.2.1]
  constructor
  · rintro t a b ⟨p,q,u,v⟩
    have z : a≠b := by
      rintro rfl
      have := d.2.1 _ _ (.step v (.self _));omega
    exact u ((HistoryClosed.detect h.1 h.2.1 p q z).mpr ((t _ _ p q z).mpr ((HistoryClosed.detect d.1 d.2.1 p q z).mp v)))
  intro t a b p q z
  rw [← HistoryClosed.detect h.1 h.2.1 p q z,← HistoryClosed.detect d.1 d.2.1 p q z]
  exact ⟨l _ _,fun v => Classical.byContradiction (fun u => t _ _ ⟨p,q,u,v⟩)⟩

theorem sufficient (h : OK I B qs A) (d : OK I B qs D) (l : ∀ x y, A x y → D x y)
    (c : ∀ a b, New I A D a b → ∃ q∈qs, Sees A q a b) :
    Match I B qs A D ↔ Substitutable I (row I A) (row I D) := by
  constructor
  · intro m
    apply (HistoryTerminal.same h d l).mpr
    intro a b e
    obtain ⟨q,t,u,v⟩ := c a b e
    exact u ((observe h t).mp ((m q t).mpr ((observe d t).mpr (through l e.2.2.2 v))))
  intro j q _
  have r := (rows h.1 d.1 h.2.1 d.2.1 h.2.2.1 d.2.2.1).mp
    ((fullKey h.1 d.1 h.2.1 d.2.1 h.2.2.1 d.2.2.1).mp j)
  unfold Reads
  rw [r]

theorem law (h : OK I B qs A) (d : ∀ D, W D → OK I B qs D)
    (l : ∀ D, W D → ∀ x y, A x y → D x y)
    (cl : ∀ D, W D → ∀ a b, New I A D a b → W (insertEdge A a b)) :
    (∀ D, W D → (Match I B qs A D ↔ Substitutable I (row I A) (row I D))) ↔
    (∀ D, W D → ∀ a b, New I A D a b → ∃ q∈qs, Sees A q a b) := by
  refine ⟨?_,fun c D w => HistoryTerminal.sufficient h (d D w) (l D w) (c D w)⟩
  intro t D w a b e
  have s := cl D w a b e
  apply (localLaw h (d _ s)).mp
  intro m
  exact (HistoryTerminal.same h (d _ s) (l _ s)).mp ((t _ s).mp m) a b
    ⟨e.1,e.2.1,e.2.2.1,.inr ⟨rfl,rfl⟩⟩

#print axioms same
#print axioms sufficient
#print axioms law
end HistoryTerminal
end Envelope

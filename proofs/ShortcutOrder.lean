import ShortcutList
namespace Envelope
namespace HistoryShortcuts
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def Names (I : Nat → Prop) (B n : Nat) (F r : Nat → Nat) :=
  (∀ i, i<n → I (F i) ∧ r (F i)=i) ∧ (∀ x, I x → r x<n ∧ F (r x)=x ∧ x<B)

def Line (I : Nat → Prop) (B : Nat) (r : Nat → Nat) (A : Nat → Nat → Prop) :=
  Rewire.Box I A B ∧ DAG A ∧ Closed I A ∧
  (∀ x y, I x → I y → A x y → r x<r y) ∧
  (∀ x y, I x → I y → r x+1=r y → A x y)

def schedule (F : Nat → Nat) (n : Nat) :=
  (gaps n).map fun p => (F p.1,F p.2)

theorem listed (h : Names I B n F r) :
    (x,y)∈HistoryShortcuts.schedule F n ↔ I x ∧ I y ∧ r x+1<r y := by
  constructor
  · intro t
    obtain ⟨⟨i,j⟩,p,e⟩ := List.mem_map.mp t
    obtain ⟨a,b⟩ := gapMem.mp p
    obtain ⟨v,z⟩ := h.1 i (by omega)
    obtain ⟨w,l⟩ := h.1 j b
    cases e
    exact ⟨v,w,by simpa only [z,l]⟩
  rintro ⟨p,q,t⟩
  exact List.mem_map.mpr ⟨(r x,r y),gapMem.mpr ⟨t,(h.2 y q).1⟩,
    Prod.ext (h.2 x p).2.1 (h.2 y q).2.1⟩

def Tests (I : Nat → Prop) (B k : Nat) (r : Nat → Nat) (t : Tester) :=
  ∀ (A D : Nat → Nat → Prop) (f g : Reader),
    Line I B r A → Line I B r D →
    HistoryEdgeCount.Has I B (row I A) f → HistoryEdgeCount.Has I B (row I D) g →
    ((readout (joint f g) t=true ↔ Substitutable I (row I A) (row I D)) ∧
      (trace (joint f g) t).length≤k ∧
      ∀ q∈trace (joint f g) t, Allowed I q.1 ∧ Allowed I q.2)

#print axioms listed
end HistoryShortcuts
end Envelope

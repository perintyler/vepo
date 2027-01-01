import TwoParentsLaw
namespace Envelope
namespace HistoryReference
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree HistoryClosed HistoryEdgeCount HistoryShortcuts HistoryTwoParents
variable {F r : Nat → Nat} {A D : Nat → Nat → Prop} {f g : Reader} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

abbrev Hints := Nat → Option Nat

def Describes (I : Nat → Prop) (r : Nat → Nat) (A : Nat → Nat → Prop) (P : Hints) :=
  ∀ x, I x → ∀ y, P x=some y ↔ A x y ∧ r x+1<r y

def Bit (B : Nat) (H : Row) (q : Ask) := Probe H B q.1.1 q.1.2 q.1.2 q.2

def SameBits (B : Nat) (H G : Row) (qs : List Ask) :=
  ∀ q∈qs, Bit B H q ↔ Bit B G q

def PairOK (I : Nat → Prop) (q : Ask) := Allowed I q ∧ q.2≤4

theorem double (l : Line I B r A) (s : Sparse I r A) (p : I x) (q : I y)
    (u : I z) (a : r x+1<r z) (b : r z+1=r y) (e : A x z ∨ A x y) :
    Bit B (row I A) (combo x y) := by
  have t : x≠y := by rintro rfl;omega
  apply (off (Rewire.cut l.1) (Rewire.units ..) p q t.symm
    (by unfold HistoryPairRead.length;omega : 1≤HistoryPairRead.length x y 2)).mpr
  rcases e with v|v
  · exact ⟨2,tight l s p q u a b v,Nat.le_refl _⟩
  exact ⟨1,(HistoryClosed.edge l.2.1 p q t).mp v,by unfold HistoryPairRead.length;omega⟩

theorem absent {P : Hints} (h : Names I B n F r) (l : Line I B r A)
    (s : Sparse I r A) (o : Describes I r A P) (p : I x) (q : I y)
    (u : I z) (a : r x+1<r z) (b : r z+1=r y) (v : P x=none)
    (w : P (F (r x+1))≠some y) :
    ¬Bit B (row I A) (combo x y) := by
  have no (i : Nat) (e : A x i) : r i=r x+1 := by
    have t := l.2.2.2.1 _ _ p (l.2.2.1 _ _ p e) e
    have j : ¬r x+1<r i := by
      intro k;have := (o _ p i).mpr ⟨e,k⟩;rw [v] at this;cases this
    omega
  have m : ∀ i, A x i → A i y → i=z := by
    intro i e d
    have t := no i e
    have j := l.2.2.1 _ _ p e
    have g : F (r x+1)=i := t ▸ (h.2 i j).2.1
    rw [g] at w
    exact False.elim (w ((o i j y).mpr ⟨d,by omega⟩))
  intro r'
  rcases (pool l s p q u a b m).mp r' with e|e <;> have := no _ e <;> omega

#print axioms double
#print axioms absent
end HistoryReference
end Envelope

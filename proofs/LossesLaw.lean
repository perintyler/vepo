import LossesCount
namespace Envelope
namespace HistoryLosses
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def Tests (C e d k : Nat) (s : Nat → Nat → Nat → Dual) :=
  ∀ (I : Nat → Prop) B x y c H G n m f g,
    Known C I B x y c H n f → Known C I B x y c G m g →
    Good C f g (decide (n=m)) (s x y c) e d k

def strategy (C k x y c : Nat) := paired (HistoryPaired.ask C k x y c)

theorem sufficient (l : depth C≤k-(e+d)) :
    HistoryLosses.Tests C e d k (HistoryLosses.strategy C k) := by
  intro I B x y c H G n m f g a b
  have p := HistoryPaired.sufficient l _ _ _ _ _ _ _ _ _ _ _ a b
  exact HistoryLosses.upper p.1 p.2 (Nat.le_refl _)

theorem necessary {s : Nat → Nat → Nat → Dual} (p : HistoryLosses.Tests C e d k s) :
    depth C≤k-(e+d) := by
  by_cases z : C≤1
  · simp [depth,z]
  let w := List.range' 2 (2*C-1)
  have a : ∀ i∈w, ∃ H, Known C Visible 3 0 1 2 H i (bit i) := by
    intro i j
    obtain ⟨b,h,rfl⟩ := List.mem_range'.mp j
    exact HistoryPaired.known (by omega) (by omega)
  have b : All C w (s 0 1 2) e d k := by
    intro i h j g
    obtain ⟨H,y⟩ := a i h
    obtain ⟨G,r⟩ := a j g
    exact p _ _ _ _ _ _ _ _ _ _ _ y r
  have st : w.Pairwise (· < ·) := List.pairwise_lt_range' 1
  have n : w.length=2*C-1 := List.length_range'
  have l : e+d<k := by
    apply Classical.byContradiction
    intro q
    have := base st b (by omega)
    omega
  exact depthLaw.mpr (by rw [← n];exact HistoryLosses.capacity st b l)

theorem law : (∃ s, HistoryLosses.Tests C e d k s) ↔ attempts C (e+d)≤k := by
  rw [← adaptiveLaw,adaptive]
  exact ⟨fun ⟨_,p⟩ => HistoryLosses.necessary p,fun l => ⟨_,HistoryLosses.sufficient l⟩⟩

theorem contrast :
    (∃ s, HistoryPaired.Tests 2 1 3 s) ∧ (¬∃ s, HistoryLosses.Tests 2 1 1 3 s) ∧
    (∃ s, HistoryLosses.Tests 2 1 1 4 s) := by
  rw [HistoryPaired.law,HistoryLosses.law,HistoryLosses.law]
  decide +kernel

#print axioms sufficient
#print axioms necessary
#print axioms law
#print axioms contrast
end HistoryLosses
end Envelope

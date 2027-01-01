import ReachFreeEdge
namespace Envelope
namespace HistoryReachFree
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {A D' : Nat → Nat → Prop}

def Closed (I : Nat → Prop) (A : Nat → Nat → Prop) := ∀ x y, I x → A x y → I y

theorem full (s : DAG A) (l : Closed I A) :
    Generated I (row I A) := by
  intro x y p q
  refine ⟨?_,fun ⟨_,t⟩ => HistoryReachFree.sound p t⟩
  rintro ⟨n,p',t⟩
  refine ⟨n,?_⟩
  clear q p'
  induction t with
  | self x => exact .self _
  | step e _ ih =>
    have q := l _ _ p e
    exact .step (unitEdge p q s ⟨p,.step e (.self _)⟩) (ih q)

theorem graphKey (h : Rewire.Box I A B) (g : Rewire.Box I D' B)
    (l : Ceiling C I (row I A)) (r : Ceiling C I (row I D'))
    (a : Generated I (row I A)) (b : Generated I (row I D')) :
    Seen I (row I A) (row I D') [0,1] ↔ Sweep (2*C+2) B I (row I A) (row I D') :=
  rawKey (Rewire.cut h) (Rewire.cut g) (Rewire.units ..) (Rewire.units ..)
    (cover l (.inr (Nat.le_refl _)) (Rewire.units ..))
    (cover r (.inr (Nat.le_refl _)) (Rewire.units ..)) a b

theorem closedKey (h : Rewire.Box I A B) (g : Rewire.Box I D' B)
    (s : DAG A) (t : DAG D') (a : Closed I A) (b : Closed I D')
    (l : Ceiling C I (row I A)) (r : Ceiling C I (row I D')) :
    Seen I (row I A) (row I D') [0,1] ↔ Sweep (2*C+2) B I (row I A) (row I D') :=
  graphKey h g l r (HistoryReachFree.full s a) (HistoryReachFree.full t b)

#print axioms full
#print axioms graphKey
#print axioms closedKey
end HistoryReachFree
end Envelope

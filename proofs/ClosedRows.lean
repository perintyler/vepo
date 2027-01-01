import ClosedArc
namespace Envelope
namespace HistoryClosed
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses HistoryUnknown HistoryReachFree
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

variable {A F' : Nat → Nat → Prop}

def Bits (B : Nat) (I : Nat → Prop) (H G : Row) :=
  ∀ x y, I x → I y → x≠y →
    (Probe H B x y y (HistoryPairRead.length x y 1) ↔
     Probe G B x y y (HistoryPairRead.length x y 1))

theorem walk (h : Rewire.Box I A B) (g : Rewire.Box I F' B)
    (s : DAG A) (t : DAG F') (a : Closed I A)
    (r : Bits B I (row I A) (row I F')) (p : I x) (w : Route A x y n) :
    Route F' x y n := by
  induction w with
  | self i => exact .self _
  | @step i j k m e _ ih =>
    have q := a i j p e
    have z : i≠j := by
      rintro rfl
      have := s i 1 (.step e (.self _))
      omega
    have b := (detect g t p q z).mpr ((r i j p q z).mp ((detect h s p q z).mp e))
    exact .step b (ih q)

theorem rows (h : Rewire.Box I A B) (g : Rewire.Box I F' B)
    (s : DAG A) (t : DAG F') (a : Closed I A) (b : Closed I F') :
    Bits B I (row I A) (row I F') ↔ row I A=row I F' := by
  constructor
  · intro r
    have r' : Bits B I (row I F') (row I A) := fun x y p q z => (r x y p q z).symm
    funext x y n
    exact propext ⟨fun v => ⟨v.1,walk h g s t a r v.1 v.2⟩,
      fun v => ⟨v.1,walk g h t s b r' v.1 v.2⟩⟩
  intro w;rw [w];intro x y p q z;exact Iff.rfl

theorem bitsOf (h : Bound I H B) (g : Bound I G B) (u : UnitRows I H) (v : UnitRows I G)
    (m : Seen I H G [0,1]) : Sweep d B I H G := by
  have b : Mixed [0,1] := mixedLaw.mp (by decide)
  have j := (HistoryShape.law h g b).mp m
  intro x y p q
  apply (chainLaw h g u v p q).mpr
  intro c n _
  let F := fun i : Nat => if i=0 then x else y
  have t : [0,1].map F=[x,y] := by simp [F]
  rw [← t]
  exact j.2 _ (.inl rfl) b _ (by rw [t];simp [Over,p,q]) c n

#print axioms walk
#print axioms rows
#print axioms bitsOf
end HistoryClosed
end Envelope

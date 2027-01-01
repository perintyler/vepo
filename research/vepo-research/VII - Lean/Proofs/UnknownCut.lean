import UnknownProbe
namespace Envelope
namespace HistoryUnknown
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type}  {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases HistorySpan HistoryPairCost HistoryLine HistoryPairProbe Transcript HistoryPairRead HistoryPairRetry HistoryPaired HistoryLosses
variable {F f D : Nat → Nat} {C lo hi fuel e a' b' : Nat} {reply : Nat → Bool} {U : Extension}

def SameChain (d B : Nat) (H G : Row) (x y : Nat) :=
  ∀ k, 1≤k → k≤d → ∀ c, Probe H B x y c k ↔ Probe G B x y c k

def Shows (d x c n : Nat) := c≠x ∧ HistoryPairRead.length x c n≤d

theorem readOne (h : Bound I H B) (g : Bound I G B) (u : UnitRows I H) (v : UnitRows I G)
    (p : I x) (q : I y) (a : SameChain d B H G x y) (r : Shows d x c n)
    (b : Best H [x,y] c n) : Best G [x,y] c n := by
  have l : 1≤HistoryPairRead.length x c n := by unfold HistoryPairRead.length;omega
  have j := (a _ l r.2 c).mp ((off h u p q r.1 l).mpr ⟨n,b,Nat.le_refl _⟩)
  obtain ⟨m,t,e⟩ := (off g v p q r.1 l).mp j
  have f : 1≤HistoryPairRead.length x c m := by unfold HistoryPairRead.length;omega
  have z := (a _ f (Nat.le_trans e r.2) c).mpr ((off g v p q r.1 f).mpr ⟨m,t,Nat.le_refl _⟩)
  obtain ⟨i,w,y'⟩ := (off h u p q r.1 f).mp z
  have := (unique b w).2
  unfold HistoryPairRead.length at e y'
  exact (show m=n by omega) ▸ t

theorem chainLaw (h : Bound I H B) (g : Bound I G B) (u : UnitRows I H) (v : UnitRows I G)
    (p : I x) (q : I y) :
    SameChain d B H G x y ↔ ∀ c n, Shows d x c n → (Best H [x,y] c n ↔ Best G [x,y] c n) := by
  constructor
  · intro a c n r
    exact ⟨readOne h g u v p q a r,
      readOne g h v u p q (fun k l t i => (a k l t i).symm) r⟩
  intro a k l t
  have f : ∀ c, c≠x → (Probe H B x y c k ↔ Probe G B x y c k) := by
    intro c z
    rw [off h u p q z l,off g v p q z l]
    exact ⟨fun ⟨n,b,m⟩ => ⟨n,(a c n ⟨z,Nat.le_trans m t⟩).mp b,m⟩,
      fun ⟨n,b,m⟩ => ⟨n,(a c n ⟨z,Nat.le_trans m t⟩).mpr b,m⟩⟩
  intro c
  by_cases z : c=x
  · subst c
    rw [baseline h u p q l,baseline g v p q l]
    exact forall_congr' fun i => forall_congr' fun e => not_congr (f i e)
  exact f c z

#print axioms readOne
#print axioms chainLaw
end HistoryUnknown
end Envelope

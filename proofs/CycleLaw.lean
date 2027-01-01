import CycleThreshold
namespace Envelope
namespace HistoryAcyclic
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth
variable {on detour : Bool}

theorem zeroLaw :
    HistoryDeepGraph.Cuts 0 k m n Q P ↔ Transfer 0 k m n Q P :=
  ⟨HistoryAcyclic.zero,fun t => cutsOf (graphsOf t)⟩

theorem rowLaw (a : 2≤k) (e : n≤1) : Transfer d k 1 n skew pairTest ↔ 2≤d := by
  constructor
  · exact fun t => Nat.le_of_not_gt fun l => obstruction a t (blind (by omega))
  exact fun l I H G B f h g r s t w p =>
    HistoryJoin.raise e ((rows a).mpr l I H G B f h g r s t w p)

theorem cuts (a : 2≤k) (b : 1≤m) (e : n≤1) :
    HistoryDeepGraph.Cuts d k m n skew pairTest ↔ 1≤d := by
  constructor
  · intro t
    apply Classical.byContradiction
    intro z
    have y : d=0 := by omega
    subst d
    exact obstruction a (zeroLaw.mp t) (empty (HistoryHorizon.lower (Nat.zero_le _) (blind (by decide))))
  exact fun l => cutsOf (graphUpper l b e)

theorem graphs (a : 2≤k) (b : 1≤m) (e : n≤1) :
    HistoryDeepGraph.Graphs d k m n skew pairTest ↔ 1≤d :=
  ⟨fun t => (HistoryAcyclic.cuts a b e).mp (cutsOf t),fun l => graphUpper l b e⟩

theorem gap (a : 2≤k) (e : n≤1) :
    HistoryDeepGraph.Graphs 1 k 1 n skew pairTest ∧
    ¬Transfer 1 k 1 n skew pairTest ∧
    Transfer 2 k 1 n skew pairTest ∧
    ¬HistoryDeepGraph.Cuts 0 k 1 n skew pairTest := by
  rw [HistoryAcyclic.graphs a (by decide) e,rowLaw a e,rowLaw a e,
    HistoryAcyclic.cuts a (by decide) e]
  decide

#print axioms zeroLaw
#print axioms rowLaw
#print axioms cuts
#print axioms graphs
#print axioms gap
end HistoryAcyclic
end Envelope

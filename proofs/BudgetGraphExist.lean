import BudgetGraphWidth
namespace Envelope
namespace HistoryBudgetGraph
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph
variable {on detour : Bool}

theorem rows : (∃ d, Transfer d k m n Q P) ↔ HistoryBudgetGraph.Criterion k m n Q P :=
  ⟨fun ⟨_,t⟩ => HistoryBudgetGraph.necessary (cutsOf (graphsOf t)),existence⟩

theorem cuts : (∃ d, Cuts d k m n Q P) ↔ ∃ d, Transfer d k m n Q P :=
  ⟨fun ⟨_,t⟩ => ⟨_,increase t⟩,fun ⟨_,t⟩ => ⟨_,cutsOf (graphsOf t)⟩⟩

theorem graphs : (∃ d, Graphs d k m n Q P) ↔ ∃ d, Transfer d k m n Q P :=
  ⟨fun ⟨_,t⟩ => ⟨_,increase (cutsOf t)⟩,fun ⟨_,t⟩ => ⟨_,graphsOf t⟩⟩

theorem normal :
    (∃ d, Cuts d k m n (listed T) P) ↔ Transfer (budget T) k m n (listed T) P := by
  rw [HistoryBudgetGraph.cuts,HistoryLong.existence]

def cutoff (m n : Nat) (T S : List Word) :=
  if n≤1 then HistoryBudget.cutoff m n T S else HistoryBudget.small S

theorem law : HistoryBudget.passes k (cutoff m n T S)=true ↔
    ∃ d, Cuts d k m n (listed T) (listed S) := by
  rw [HistoryBudgetGraph.cuts,← HistoryLong.decision,HistoryLong.enough,cutoff]
  split <;> rfl

theorem threshold (t : cutoff m n T S=some a) (k : Nat) :
    (∃ d, Graphs d k m n (listed T) (listed S)) ↔ k<a := by
  rw [HistoryBudgetGraph.graphs,← HistoryBudgetGraph.cuts,← law,t,HistoryBudget.passes]
  simp

theorem uniform : cutoff m n T S=none ↔
    ∃ d, ∀ k, Transfer d k m n (listed T) (listed S) := by
  constructor
  · intro t
    refine ⟨budget T,fun k => normal.mp (law.mp ?_)⟩
    rw [t]
    rfl
  rintro ⟨d,h⟩
  cases t : cutoff m n T S with
  | none => rfl
  | some a =>
    exact (Nat.lt_irrefl a ((threshold t a).mp ⟨d,graphsOf (h a)⟩)).elim

#print axioms rows
#print axioms cuts
#print axioms graphs
#print axioms normal
#print axioms law
#print axioms threshold
#print axioms uniform
end HistoryBudgetGraph
end Envelope

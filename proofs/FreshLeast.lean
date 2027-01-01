import FreshDecision
namespace Envelope
namespace HistoryFreshSolve
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f : Nat → Nat} {A C D : Word}

def options (k m n : Nat) (T S : List Word) :=
  (List.range (HistoryHorizon.budget T+1)).filter fun d => check d k m n T S

def minimum (k m n : Nat) (T S : List Word) := (options k m n T S).min?

theorem optionLaw :
    d∈options k m n T S ↔ d≤HistoryHorizon.budget T ∧ Transfer d k m n (listed T) (listed S) := by
  simp only [options,List.mem_filter,List.mem_range,Nat.lt_succ_iff,HistoryFreshSolve.law]

theorem bounded (t : Transfer d k m n (listed T) (listed S)) :
    min d (HistoryHorizon.budget T)∈options k m n T S := by
  apply optionLaw.mpr
  by_cases l : d≤HistoryHorizon.budget T
  · rw [Nat.min_eq_left l]
    exact ⟨l,t⟩
  rw [Nat.min_eq_right (by omega)]
  refine ⟨Nat.le_refl _,?_⟩
  by_cases b : n≤1
  · exact (HistoryHorizon.finite b).mpr (HistoryHorizon.ordinary t)
  exact (HistoryDeep.law (by omega)).mpr ((HistoryDeep.law (by omega)).mp t)

theorem least (p : minimum k m n T S=some a) :
    Transfer d k m n (listed T) (listed S) ↔ a≤d := by
  have z := List.min?_eq_some_iff.mp p
  exact ⟨fun t => Nat.le_trans (z.2 _ (bounded t)) (Nat.min_le_left ..),
    fun l => HistoryUnarySolve.grow l (optionLaw.mp z.1).2⟩

theorem impossible : minimum k m n T S=none ↔ ¬∃ d, Transfer d k m n (listed T) (listed S) := by
  constructor
  · rintro p ⟨d,t⟩
    have a := bounded t
    rw [List.min?_eq_none_iff.mp p] at a
    exact List.not_mem_nil a
  intro z
  cases e : minimum k m n T S with
  | none => rfl
  | some a => exact (z ⟨a,(least e).mpr (Nat.le_refl _)⟩).elim

#print axioms optionLaw
#print axioms bounded
#print axioms least
#print axioms impossible
end HistoryFreshSolve
end Envelope

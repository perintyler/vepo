import UnaryFailure
namespace Envelope
namespace HistoryUnarySolve
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph HistoryBoth HistorySharp HistoryMutual HistoryAliases
variable {F f : Nat → Nat} {A C D : Word}

def options (k : Nat) (T S : List Word) :=
  (List.range (HistoryHorizon.budget T+1)).filter fun d => check d k T S

def minimum (k : Nat) (T S : List Word) := (options k T S).min?

theorem optionLaw :
    d∈options k T S ↔ d≤HistoryHorizon.budget T ∧ Transfer d k 1 1 (listed T) (listed S) := by
  simp only [options,List.mem_filter,List.mem_range,Nat.lt_succ_iff,HistoryUnarySolve.law]

theorem grow (l : a≤d) (t : Transfer a k m n Q P) : Transfer d k m n Q P := by
  intro I H G B i h g r s q
  apply t I H G B i h g r s
  rintro w p E z x y b ⟨v,u,o⟩
  exact q w p E z x y b ⟨v,Nat.le_trans u l,o⟩

theorem bounded (t : Transfer d k 1 1 (listed T) (listed S)) :
    min d (HistoryHorizon.budget T)∈options k T S := by
  apply optionLaw.mpr
  by_cases l : d≤HistoryHorizon.budget T
  · rw [Nat.min_eq_left l]
    exact ⟨l,t⟩
  rw [Nat.min_eq_right (by omega)]
  exact ⟨Nat.le_refl _,(HistoryHorizon.finite (Nat.le_refl _)).mpr (HistoryHorizon.ordinary t)⟩

theorem least (p : minimum k T S=some a) :
    Transfer d k 1 1 (listed T) (listed S) ↔ a≤d := by
  have z := List.min?_eq_some_iff.mp p
  exact ⟨fun t => Nat.le_trans (z.2 _ (bounded t)) (Nat.min_le_left ..),
    fun l => grow l (optionLaw.mp z.1).2⟩

theorem impossible : minimum k T S=none ↔ ¬∃ d, Transfer d k 1 1 (listed T) (listed S) := by
  constructor
  · rintro p ⟨d,t⟩
    have a := bounded t
    rw [List.min?_eq_none_iff.mp p] at a
    exact List.not_mem_nil a
  intro z
  cases e : minimum k T S with
  | none => rfl
  | some a => exact (z ⟨a,(least e).mpr (Nat.le_refl _)⟩).elim

#print axioms optionLaw
#print axioms grow
#print axioms bounded
#print axioms least
#print axioms impossible
end HistoryUnarySolve
end Envelope

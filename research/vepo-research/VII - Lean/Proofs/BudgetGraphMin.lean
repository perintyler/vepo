import BudgetGraphExist
namespace Envelope
namespace HistoryBudgetGraph
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistoryDeepGraph
variable {on detour : Bool}

def poolWords (T : List Word) := T.filter HistorySolver.mixed

theorem poolLaw : w∈poolWords T ↔ listed T w ∧ Mixed w := by
  simp [poolWords,listed,mixedEq]

def minimum (k n : Nat) (T S : List Word) : Option Nat :=
  if HistoryBudget.check k 0 n T S then
    if 2≤k ∧ HistoryOld.active S then
      ((poolWords T).minOn? width).map fun w => width w-2
    else some 0
  else none

theorem isolated : (minimum k n T S).any (fun i => decide (i≤d))=true ↔
    Cuts d k 0 n (listed T) (listed S) := by
  rw [zeroCuts,HistoryHorizon.zero,minimum]
  split
  · next h =>
    have j := HistoryBudget.law.mp h
    rw [and_iff_right j]
    split
    · next p =>
      have a := HistoryOld.activeLaw.mp p.2
      obtain ⟨x,b,c⟩ := needed j p.1 a
      cases e : (poolWords T).minOn? width with
      | none => exact (noMin.mp e x (poolLaw.mpr ⟨b,c⟩)).elim
      | some y =>
        have s := poolLaw.mp (List.minOn?_mem e)
        simp only [Option.map_some,Option.any_some,decide_eq_true_eq]
        constructor
        · intro l _ _
          exact ⟨y,s.1,s.2,by omega⟩
        intro t
        obtain ⟨w,q,m,l⟩ := t p.1 a
        have := minBound e (poolLaw.mpr ⟨q,m⟩)
        omega
    next p =>
      exact iff_of_true (by simp) (fun e t => False.elim (p ⟨e,HistoryOld.activeLaw.mpr t⟩))
  next h =>
    exact iff_of_false (by simp) fun t => h (HistoryBudget.law.mpr t.1)

theorem failure : minimum k n T S=none ↔ ¬∃ d, Transfer d k 0 n (listed T) (listed S) := by
  constructor
  · rintro h ⟨d,p⟩
    have t := isolated.mpr (zeroCuts.mpr p)
    simp [h] at t
  intro h
  cases e : minimum k n T S with
  | none => rfl
  | some d =>
    exact (h ⟨d,zeroCuts.mp (isolated.mp (by simp [e]))⟩).elim

#print axioms poolLaw
#print axioms isolated
#print axioms failure
end HistoryBudgetGraph
end Envelope

import JoinKey
namespace Envelope
namespace HistoryJoin
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule

def Tests (k m n : Nat) (Q P : Policy) :=
  ∀ (I : Nat → Prop) H G B, Fits k I → Bound I H B → Bound I G B →
    UnitRows I H → UnitRows I G →
    (∀ w, Q w → AtMost m I H G w) → ∀ w, P w → AtMost n I H G w

theorem fullSource (a : 2≤m) (b : 1≤n) : Tests k m n Q P ↔ Within k Q P := by
  rw [← HistoryLine.universal b]
  constructor
  · intro t I H G B x h g r s q
    exact t I H G B x h g r s (fun _ p => (complete h g a).mpr (q _ p))
  intro t I H G B x h g r s q
  exact t I H G B x h g r s (fun _ p => (complete h g a).mp (q _ p))

theorem oneSource (b : 2≤n) :
    Tests k 1 n Q P ↔ (k<2 ∨ ∀ w, P w → ¬Mixed w) := by
  rw [← HistoryBoth.upgrade (Q:=Q)]
  constructor
  · intro t I H G B x h g r s q w p
    exact (complete h g b).mp (t I H G B x h g r s q w p)
  intro t I H G B x h g r s q w p
  exact (complete h g b).mpr (t I H G B x h g r s q w p)

theorem law (a : 1≤m) (b : 1≤n) :
    Tests k m n Q P ↔
    if m=1 ∧ 2≤n then (k<2 ∨ ∀ w, P w → ¬Mixed w) else Within k Q P := by
  split
  · next t => rw [t.1];exact oneSource t.2
  by_cases l : 2≤m
  · exact fullSource l b
  rw [show m=1 by omega,show n=1 by omega]
  exact HistoryBoth.law

#print axioms fullSource
#print axioms oneSource
#print axioms law
end HistoryJoin
end Envelope

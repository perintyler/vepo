import CountTests
namespace Envelope
namespace HistoryCounts
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryKCost

theorem seven : price 2 7=8 ∧ price 3 7=9 ∧ price 4 7=6 := by
  decide +kernel

theorem reversal (n : Nat) :
    (Feasible 2 (List.range 7) n ↔ 8≤n) ∧
    (Feasible 3 (List.range 7) n ↔ 9≤n) ∧
    (Feasible 4 (List.range 7) n ↔ 6≤n) := by
  simp only [exactPrice,seven.1,seven.2.1,seven.2.2,and_self,iff_self]

theorem earlier (h : d<7) (b : 2≤k) (e : k+1<d) : price (k+1) d≤price k d := by
  have check : (List.range 7).all (fun m =>
      (List.range m).all fun i =>
        decide (2≤i → i+1<m → price (i+1) m≤price i m)) = true := by
    decide +kernel
  have a := List.all_eq_true.mp check d (List.mem_range.mpr h)
  exact of_decide_eq_true (List.all_eq_true.mp a k (List.mem_range.mpr (by omega))) b e

theorem first :
    (∀ d<7, ∀ k, 2≤k → k+1<d → price (k+1) d≤price k d) ∧
    price 2 7<price 3 7 ∧ price 4 7<price 3 7 :=
  ⟨fun _ h _ => earlier h,by rw [seven.1,seven.2.1];decide,
   by rw [seven.2.2,seven.2.1];decide⟩

#print axioms earlier
#print axioms first
#print axioms seven
#print axioms reversal
end HistoryCounts
end Envelope

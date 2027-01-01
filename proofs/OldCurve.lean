import OldDetect
namespace Envelope
namespace HistoryOld
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero

theorem goodLaw (l : 1≤m) :
    good k T S=true ↔ Tests k m 0 (listed T) (listed S) := by
  rw [law l,good,diagnose,Check]
  cases a : active T with
  | true =>
    have z : HistoryZero.Needed k (listed T) (listed S) := fun _ _ => activeLaw.mp a
    rw [ite_eq_left rfl,and_iff_right z]
    cases t : (missing T S).minOn? width with
    | none =>
      exact iff_of_true rfl fun w h => (noMin.mp t w (missingLaw.mpr h)).elim
    | some v =>
      simp only [Option.map_some,Option.all_some,price,Bool.false_eq_true,ite_false,
        decide_eq_true_eq]
      exact ⟨fun b _ p => Nat.lt_of_lt_of_le b (minBound t (missingLaw.mpr p)),
        fun y => y v (missingLaw.mp (List.minOn?_mem t))⟩
  | false =>
    rw [ite_eq_right Bool.false_ne_true]
    cases t : S.find? HistorySolver.mixed with
    | none =>
      have b : ∀ w, listed S w → ¬Mixed w :=
        fun w p h => List.find?_eq_none.mp t w p (mixedEq.mpr h)
      exact iff_of_true rfl ⟨fun _ ⟨w,p,z⟩ => (b w p z).elim,fun _ p => (b _ p.1 p.2.1).elim⟩
    | some v =>
      have z : HistoryZero.Active (listed S) :=
        ⟨v,List.mem_of_find?_eq_some t,mixedEq.mp (List.find?_some t)⟩
      simp only [Option.map_some,Option.all_some,price,ite_true,decide_eq_true_eq]
      exact ⟨fun b => ⟨fun y => (Nat.not_le_of_lt b y).elim,fun _ p => small p.2.1 b⟩,
        fun p => Nat.lt_of_not_ge fun h => off a (p.1 h z)⟩

theorem threshold {r : Reason} (a : diagnose T S=some r) (l : 1≤m) :
    Tests k m 0 (listed T) (listed S) ↔ k<price r := by
  rw [← goodLaw l,good,a,Option.all_some,decide_eq_true_eq]

theorem safe (a : diagnose T S=none) (l : 1≤m) :
    Tests k m 0 (listed T) (listed S) := by
  rw [← goodLaw l,good,a]
  rfl

#print axioms goodLaw
#print axioms threshold
#print axioms safe
end HistoryOld
end Envelope

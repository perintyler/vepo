import OldCurve
namespace Envelope
namespace HistoryOld
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero

def Certificate (Q P : Policy) (r : Reason) :=
  P r.2 ∧ Mixed r.2 ∧ 2≤price r ∧
  if r.1 then
    ¬HistoryZero.Active Q ∧ Agree Q Visible (edge true) (edge false) ∧
      ¬AtMost 0 Visible (edge true) (edge false) r.2
  else
    Example Q P r.2 ∧ Named r.2 id ∧ Over (members r.2) (r.2.map id) ∧
    (∀ on, Picks (HistoryReplay.old r.2 on) r.2 (center r.2) ↔ on=true) ∧
    ¬Same (HistoryReplay.old r.2 true) (HistoryReplay.old r.2 false) r.2

theorem reason {r : Reason} (p : diagnose T S=some r) :
    Certificate (listed T) (listed S) r := by
  unfold diagnose at p
  cases a : active T with
  | true =>
    rw [a,ite_eq_left rfl] at p
    obtain ⟨w,t,rfl⟩ := Option.map_eq_some_iff.mp p
    have b := missingLaw.mp (List.minOn?_mem t)
    exact ⟨b.1,b.2.1,mixedLaw.mpr b.2.1,witness b⟩
  | false =>
    rw [a,ite_eq_right Bool.false_ne_true] at p
    obtain ⟨w,t,rfl⟩ := Option.map_eq_some_iff.mp p
    have b := mixedEq.mp (List.find?_some t)
    exact ⟨List.mem_of_find?_eq_some t,b,Nat.le_refl _,off a,padding (off a) b⟩

theorem decision (l : 1≤m) (T S : List Word) :
    match diagnose T S with
    | none => ∀ k, Tests k m 0 (listed T) (listed S)
    | some r => Certificate (listed T) (listed S) r ∧
        ∀ k, Tests k m 0 (listed T) (listed S) ↔ k<price r := by
  cases t : diagnose T S with
  | none => exact fun _ => safe t l
  | some r => exact ⟨reason t,fun _ => threshold t l⟩

#print axioms reason
#print axioms decision
end HistoryOld
end Envelope

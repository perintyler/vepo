import ZeroWide
namespace Envelope
namespace HistoryOld
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero

def Gap (Q P : Policy) (w : Word) :=
  P w ∧ Mixed w ∧ ¬∃ u, Q u ∧ Matches u w

def Check (k : Nat) (Q P : Policy) :=
  HistoryZero.Needed k Q P ∧ ∀ w, Gap Q P w → k<width w

theorem miss (p : Gap Q P w) : Miss Q P w :=
  ⟨HistoryInterface.self p.1 p.2.1 (Nat.le_refl _),p.2.2⟩

theorem change (m : Mixed w) :
    ¬Same (HistoryReplay.old w true) (HistoryReplay.old w false) w := by
  intro t
  obtain ⟨_,_,z⟩ := (t.2.1 _).mp ⟨HistoryShape.two m,_,before m⟩
  exact after m z

theorem necessary (t : Tests k m n Q P) : Check k Q P := by
  refine ⟨needed t,fun w p => Nat.lt_of_not_ge fun l => ?_⟩
  have q := (exampleOf (miss p)).2.2.2.2.2.2.1
  have r := t _ _ _ _ (HistoryInterface.capLaw.mpr l) (oldBound w true) (oldBound w false)
    (Rewire.units _ _) (Rewire.units _ _) (fun v s E a b c _ => q v s E a b c) w p.1
  apply change p.2.1
  have y := HistoryZero.old (oldBound w true) (oldBound w false)
    (HistoryJoin.raise (Nat.zero_le n) r) id (fun _ _ _ _ e => e) (by simp [Over,members])
  simpa using y

#print axioms miss
#print axioms change
#print axioms necessary
end HistoryOld
end Envelope

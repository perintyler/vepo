import OldLaw
namespace Envelope
namespace HistoryOld
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero

open CoverDAG

def packet (w : Word) :=
  (w.eraseDups,emit w (owner w) true,emit w (owner w) false,w,center w)

theorem witness (t : Gap Q P w) :
    Example Q P w ∧ Named w id ∧ Over (members w) (w.map id) ∧
    (∀ on, Picks (HistoryReplay.old w on) w (center w) ↔ on=true) ∧
    ¬Same (HistoryReplay.old w true) (HistoryReplay.old w false) w := by
  refine ⟨exampleOf (miss t),fun _ _ _ _ e => e,by simp [Over,members],?_,change t.2.1⟩
  intro on
  cases on with
  | false => exact ⟨fun ⟨_,_,q⟩ => (after t.2.1 q).elim,by simp⟩
  | true => exact ⟨fun _ => rfl,fun _ => ⟨HistoryShape.two t.2.1,_,before t.2.1⟩⟩

theorem padding (t : ¬HistoryZero.Active Q) (z : Mixed w) :
    Agree Q Visible (edge true) (edge false) ∧
    ¬AtMost 0 Visible (edge true) (edge false) w := by
  constructor
  · intro v p
    exact (HistoryShape.alone (bound true) (bound false) (fun m => t ⟨v,p,m⟩)).mpr
      (units (unit true) (unit false))
  exact fun q => differs (HistoryZero.reach (bound true) (bound false) z q)

#print axioms witness
#print axioms padding
end HistoryOld
end Envelope

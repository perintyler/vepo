import SharpProjection
namespace Envelope
namespace HistorySharp
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon
variable {on detour : Bool}

theorem visible (a : Mixed w) (l : w.length≤width u) :
    ¬AtMost 1 (members w) (menu w true) (menu w false) u := by
  intro y
  obtain ⟨v,p,b,F,q⟩ := HistoryWidth.generate (u:=u) (v:=w) a (positive a) l (fun _ => rfl)
  have z := HistoryBoth.extract (bounds w true) (bounds w false) y p b F
    (fun _ t => HistoryCover.support q (positive a) t) (center w)
  have h := HistoryShape.two a
  have g : 2≤(v.map F).length := by simpa using HistoryShape.two b
  have j : Picks (menu w true) w (center w) := ⟨h,_,HistoryCover.hit a⟩
  have e := (HistoryBoth.proportional q g h).mp
    (z.mp ((HistoryBoth.proportional q g h).mpr j))
  obtain ⟨_,_,r⟩ := e
  obtain ⟨x,m,_⟩ := a
  obtain ⟨_,t⟩ := Copies.common r.1 x m
  exact Bool.false_ne_true ((centerRow m).mp t).1

theorem threshold (a : Mixed w) (m : CoprimeCount w) (t : Dense w)
    (f : Fits k (members w)) (l : w.length=width u) (b : ¬w.length ∣ u.length) :
    Transfer d k 1 1 (listed [u]) (listed [u]) ↔ width u≤d := by
  constructor
  · intro h
    apply Nat.le_of_not_gt
    intro j
    apply visible a (Nat.le_of_eq l)
    apply h _ _ _ _ f (bounds w true) (bounds w false) (HistoryCover.unit ..)
      (HistoryCover.unit ..) _ u (by simp [listed])
    intro v p
    rw [List.mem_singleton.mp p]
    exact hidden m t (by omega) b
  intro z
  intro I H G B _ h g _ _ q v p
  have e := List.mem_singleton.mp p
  exact (pairOne h g (e.symm ▸ z : width v≤d)).mp (q v p)

#print axioms visible
#print axioms threshold
end HistorySharp
end Envelope

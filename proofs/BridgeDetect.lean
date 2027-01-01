import BridgeView
namespace Envelope
namespace HistoryBridge
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry
variable {on : Bool}

theorem detect (p : Mark w a b) :
    (∀ u, Q u → AtMost 0 (members w) (history w a b true) (history w a b false) u) ↔
      ¬Supplied Q w := by
  have h := cut (finite p true)
  have g := cut (finite p false)
  constructor
  · rintro t ⟨u,q,m,f,d,r⟩
    have y : Mixed w := ⟨a,p.1,b,p.2.1,p.2.2⟩
    have o : Over (members w) (u.map f) :=
      fun _ x => HistoryCover.support r (HistoryAtom.positive y) x
    exact (view p (fun _ e => o _ e)).mp (HistoryZero.old h g (t _ q) f d o)
      (by simpa using HistoryShape.two m) r
  intro t u q
  by_cases m : Mixed u
  · apply HistoryZero.sufficient (fun i j x y _ => reach p i j x y) _ m
    intro f n o
    exact (view p (fun _ r => o _ r)).mpr fun _ r => t ⟨u,q,m,f,n,r⟩
  exact (HistoryZero.alone h g m).mpr (HistoryCover.units (Rewire.units ..) (Rewire.units ..))

theorem identity (p : Mark w a b) (n : Nat) :
    ¬AtMost n (members w) (history w a b true) (history w a b false) w := by
  intro t
  have d := HistoryZero.old (cut (finite p true)) (cut (finite p false))
    (HistoryJoin.raise (Nat.zero_le n) t) id (fun _ _ _ _ e => e) (by simp [Over,members])
  rw [List.map_id] at d
  exact (changed p).2 ((d.2.1 _).mp (changed p).1)

theorem projected (p : Mark w a b) (l : 1≤n) (q : Targets k P w) :
    ¬∀ u, P u → AtMost n (members w) (history w a b true) (history w a b false) u := by
  intro t
  obtain ⟨u,⟨m,v,r,d⟩,f,e⟩ := q.2.2
  have y := HistoryBoth.extract (cut (finite p true)) (cut (finite p false))
    (HistoryJoin.raise l (t v r)) d m f (by rw [← e];exact fun _ b => b)
  subst w
  exact (changed p).2 ((y _).mp (changed p).1)

#print axioms detect
#print axioms identity
#print axioms projected
end HistoryBridge
end Envelope

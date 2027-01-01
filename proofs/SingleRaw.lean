import SingleHidden
namespace Envelope
namespace HistorySingle
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistorySharp
variable {on detour : Bool}

def realizes (u w : Word) := (HistorySolver.images u w.eraseDups).any fun v =>
  HistorySolver.ratio v w

theorem raw (l : 0<w.length) : realizes u w=false ↔ Missing u w := by
  rw [← Bool.not_eq_true]
  simp only [realizes,List.any_eq_true,HistorySolver.image,HistorySolver.ratio,
    List.isPerm_iff,← HistoryCover.cross]
  constructor
  · intro h f q
    exact h ⟨_,⟨⟨f,rfl⟩,fun _ t => List.mem_eraseDups.mpr (HistoryCover.support q l t)⟩,q⟩
  rintro h ⟨_,⟨⟨f,rfl⟩,_⟩,q⟩
  exact h f q

theorem length (m : CoprimeCount w) (l : ¬w.length ∣ u.length) : Missing u w := by
  intro f q
  exact l (by simpa using divides m q)

theorem visible (p : Mark w a b) (l : w.length≤width u) :
    ¬AtMost 1 (members w) (link w a b true) (link w a b false) u := by
  have a' : Mixed w := ⟨a,p.1,b,p.2⟩
  intro y
  obtain ⟨v,e,h,F,q⟩ := HistoryWidth.generate (u:=u) (v:=w) a' (positive a') l (fun _ => rfl)
  have z := HistoryBoth.extract (HistoryDirect.bound p true) (HistoryDirect.bound p false) y e h F
    (fun _ t => HistoryCover.support q (positive a') t) (center w)
  have j := HistoryShape.two a'
  have g : 2≤(v.map F).length := by simpa using HistoryShape.two h
  exact (change p).2 ((HistoryBoth.proportional q g j).mp
    (z.mp ((HistoryBoth.proportional q g j).mpr (change p).1)))

theorem threshold (j : Mark w a b) (m : CoprimeCount w) (t : Heavy w b)
    (f : Fits k (members w)) (l : w.length=width u) (miss : Missing u w) :
    Transfer d k 1 1 (listed [u]) (listed [u]) ↔ width u≤d := by
  constructor
  · intro h
    apply Nat.le_of_not_gt
    intro u'
    apply HistorySingle.visible j (Nat.le_of_eq l)
    apply h _ _ _ _ f (HistoryDirect.bound j true) (HistoryDirect.bound j false)
      (HistoryDirect.unit ..) (HistoryDirect.unit ..) _ u (by simp [listed])
    intro v p
    rw [List.mem_singleton.mp p]
    exact HistorySingle.hidden j m t (by omega) miss
  intro z I H G B _ h g _ _ q v p
  have e := List.mem_singleton.mp p
  exact (pairOne h g (e.symm ▸ z : width v≤d)).mp (q v p)

#print axioms raw
#print axioms length
#print axioms visible
#print axioms threshold
end HistorySingle
end Envelope

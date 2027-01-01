import SingleEntry
namespace Envelope
namespace HistorySingle
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon HistorySharp
variable {on detour : Bool}

def Heavy (w : Word) (b : Nat) := ∀ x∈w, x≠b → 2≤w.count x

theorem avoid (m : CoprimeCount w) (t : Heavy w b) (l : d<w.length)
    (p : Mark w a b) (r : UnitRows (members w) H)
    (e : Reach H a b) (s : Separate (members w) H E)
    (o : Over (Leaves.Vis (members w) E) u)
    (z : Prune.Via (members w) E (maxima (Path E H) u) v)
    (j : 0<v.length) (f : Fits d E.fresh) : ¬Ratio v w := by
  intro q
  have g := Nat.le_of_dvd j (divides m q)
  have y := HistoryCover.support (u:=w) (v:=v) (fun x => (q x).symm) j p.1
  have h : Over E.fresh (maxima (Path E H) u) := by
    intro i x
    refine (o i (List.mem_eraseDups.mp (List.mem_filter.mp x).1)).resolve_left ?_
    intro a'
    have ib : i≠b := by
      intro u'
      subst i
      exact masked s z y e p.2.2 x
    have c : 2≤v.count i := by
      apply Nat.le_of_mul_le_mul_left _ (show 0<w.length by omega)
      rw [q i]
      exact Nat.mul_le_mul g (t _ a' ib)
    have := single r z a' x
    omega
  have u' := overCap f h
  rw [nodupWidth (w:=maxima (Path E H) u) (List.filter_sublist.nodup (Arms.distinct _)),
    ← size z] at u'
  omega

theorem equal : Leaves.ReachEq (members w) (link w a b true) (link w a b false) := by
  intro x y p q
  by_cases z : x=y
  · subst x
    exact ⟨fun _ => ⟨0,(HistoryDirect.unit ..).refl _ q⟩,fun _ => ⟨0,(HistoryDirect.unit ..).refl _ q⟩⟩
  exact HistoryDirect.reach _ _ p q z

#print axioms avoid
#print axioms equal
end HistorySingle
end Envelope

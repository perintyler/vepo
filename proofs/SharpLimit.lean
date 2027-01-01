import SharpEntry
namespace Envelope
namespace HistorySharp
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistorySolver HistoryLeast HistoryCaps HistoryReplay HistorySchedule HistoryJoin HistoryZero HistoryDirect Rewire Rewire.Geometry HistoryHorizon
variable {on detour : Bool}

theorem allFresh (r : UnitRows I H) (o : Over (Leaves.Vis I E) u)
    (p : Prune.Via I E (maxima (Path E H) u) v)
    (many : ∀ x, I x → 2≤v.count x) (f : Fits d E.fresh) : v.length≤d := by
  have q : Over E.fresh (maxima (Path E H) u) := by
    intro i b
    refine (o i (List.mem_eraseDups.mp (List.mem_filter.mp b).1)).resolve_left ?_
    intro z
    have := single r p z b
    have := many i z
    omega
  have l := overCap f q
  rw [nodupWidth (w:=maxima (Path E H) u) (List.filter_sublist.nodup (Arms.distinct _))] at l
  rwa [size p]

def Dense (w : Word) := ∀ x∈w, 2≤w.count x
def CoprimeCount (w : Word) := ∃ i, Nat.Coprime w.length (w.count i)

theorem divides (m : CoprimeCount w) (q : Ratio v w) : w.length ∣ v.length := by
  obtain ⟨i,c⟩ := m
  exact c.dvd_of_dvd_mul_right ⟨_,(q i).symm⟩

theorem repeated (m : CoprimeCount w) (t : Dense w) (a : 0<w.length)
    (b : 0<v.length) (q : Ratio v w) : ∀ x∈w, 2≤v.count x := by
  intro x p
  have l := Nat.le_of_dvd b (divides m q)
  apply Nat.le_of_mul_le_mul_left _ a
  rw [q x]
  exact Nat.mul_le_mul l (t _ p)

theorem avoid (m : CoprimeCount w) (t : Dense w) (l : d<w.length)
    (r : UnitRows (members w) H) (o : Over (Leaves.Vis (members w) E) u)
    (p : Prune.Via (members w) E (maxima (Path E H) u) v)
    (b : 0<v.length) (f : Fits d E.fresh) : ¬Ratio v w := by
  intro q
  have a := allFresh r o p (repeated m t (by omega) b q) f
  have := Nat.le_of_dvd b (divides m q)
  omega

#print axioms allFresh
#print axioms divides
#print axioms repeated
#print axioms avoid
end HistorySharp
end Envelope

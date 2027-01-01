import IsoMatch
namespace Envelope
namespace HistoryIso
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth

theorem singleton (m : Mixed v) :
    Implies (One u) (One v) ↔ Matches u v := unitLaw.trans (oneMatch m)

theorem congruent (a : Mixed u) (m : Mixed v) :
    Equivalent (One u) (One v) ↔ Profile u v := by
  rw [Equivalent,singleton m,singleton a,bothWays a m]

theorem trans (m : Mixed w) (r : Matches u v) (s : Matches v w) : Matches u w :=
  (singleton m).mp (compose ((singleton (hasMixed s)).mpr r) ((singleton m).mpr s))

theorem related (m : Mixed w) (r : Implies P (One w)) :
    ∃ u, P u ∧ Matches u w := (HistoryAtom.target m).mp (unitLaw.mp r)

theorem implied (b : Basis P S) (p : u∈S) : Implies P (One u) :=
  localLaw.mp b.same.2 u p

theorem apart (b : Basis P S) (p : u∈S) (q : v∈S) (r : Matches u v) : u=v := by
  apply Classical.byContradiction
  intro z
  exact (necessary b v q).2 u ((List.mem_erase_of_ne z).mpr p) r

def Peak (P : Policy) (v : Word) :=
  Mixed v ∧ Implies P (One v) ∧ ∀ u, Implies P (One u) → Matches u v → Matches v u

theorem maximal (b : Basis P S) (p : v∈S) : Peak P v := by
  have m := (necessary b v p).1
  refine ⟨m,implied b p,?_⟩
  intro u t r
  obtain ⟨w,q,a⟩ := related (hasMixed r) (compose b.same.1 t)
  exact (apart b q p (trans m a r)) ▸ a

theorem represents (b : Basis P S) (t : Peak P v) :
    ∃ u∈S, Profile u v := by
  obtain ⟨w,p,h⟩ := related t.1 (compose b.same.1 t.2.1)
  exact ⟨w,p,(bothWays (hasMixed h) t.1).mp ⟨h,t.2.2 _ (implied b p) h⟩⟩

#print axioms congruent
#print axioms trans
#print axioms maximal
#print axioms represents
end HistoryIso
end Envelope

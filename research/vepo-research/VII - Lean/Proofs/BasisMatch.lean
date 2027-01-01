import BasisCost
namespace Envelope
namespace HistoryBasis
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom Transcript

def Independent (S : List Word) :=
  ∀ w∈S, Mixed w ∧ ∀ v∈S.erase w, ¬Matches v w

theorem without (p : w∈S) :
    Implies (listed (S.erase w)) (listed S) ↔ Implies (listed (S.erase w)) (One w) := by
  rw [Implies,localLaw]
  constructor
  · exact fun t => t w p
  intro r v q
  by_cases e : v=w
  · exact e.symm ▸ r
  apply includeAll
  intro x a
  exact (show x=v from a).symm ▸ (List.mem_erase_of_ne e).mpr q

theorem necessary (b : Basis P S) : Independent S := by
  intro w p
  have z : ¬Implies (listed (S.erase w)) (One w) :=
    fun h => b.essential w p (compose ((without p).mpr h) b.same.1)
  have m : Mixed w := Classical.byContradiction fun h => z (trivialUnit h)
  exact ⟨m,fun v q t => z (unitLaw.mpr ((target m).mpr ⟨v,q,t⟩))⟩

theorem sufficient (e : Equivalent (listed S) P) (d : Independent S) : Basis P S := by
  refine ⟨e,?_⟩
  intro w p h
  have u := (without p).mp (compose h e.2)
  obtain ⟨v,q,t⟩ := (target (d w p).1).mp (unitLaw.mp u)
  exact (d w p).2 v q t

theorem testBasis : Basis P S ↔ Equivalent (listed S) P ∧ Independent S :=
  ⟨fun t => ⟨t.same,necessary t⟩,fun t => sufficient t.1 t.2⟩

#print axioms without
#print axioms testBasis
end HistoryBasis
end Envelope

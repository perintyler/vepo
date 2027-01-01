import AtomMember
namespace Envelope
namespace HistoryAtom
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q : Word → Prop} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover

theorem localLaw {V : (Nat → Prop) → Row → Prop} :
    Dominates V Q P ↔ ∀ w, P w → Dominates V Q (One w) := by
  constructor
  · intro z w t I H G B h g a b r v p
    exact z I H G B h g a b r v ((show v=w from p).symm ▸ t)
  intro z I H G B h g a b r w p
  exact z w p I H G B h g a b r w rfl

theorem unitFamily : Dominates UnitRows Q P ↔
    ∀ w, P w → Mixed w → ∃ u, Q u ∧ Dominates UnitRows (One u) (One w) := by
  rw [localLaw]
  constructor
  · exact fun h w p m => (single m).mp (h w p)
  intro h w p
  by_cases m : Mixed w
  · exact (single m).mpr (h w p m)
  exact trivialUnit m

theorem family : Dominates AllRows Q P ↔
    ∀ w, P w → 2≤w.length → ∃ u, Q u ∧ Dominates AllRows (One u) (One w) := by
  rw [localLaw]
  constructor
  · exact fun h w p m => (singleGeneral m).mp (h w p)
  intro h w p
  by_cases l : 2≤w.length
  · exact (singleGeneral l).mpr (h w p l)
  exact enough (unitLaw.mp (trivialUnit (fun m => l (HistoryShape.two m))))
    (fun e => (l (oneEnabled.mp e)).elim)

#print axioms localLaw
#print axioms unitFamily
#print axioms family
end HistoryAtom
end Envelope

import BinaryTree
namespace Envelope
namespace HistoryBinary
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface

theorem answer : Possible k P ↔ k<2 ∨ Testable P := by
  by_cases t : 2≤k
  · rw [atCap,byAnyTree,HistoryBinary.capLaw t,byAnyTree]
    exact ⟨Or.inr,fun h => h.resolve_left (by omega)⟩
  have l : k<2 := by omega
  exact ⟨fun _ => .inl l,fun _ =>
    ⟨Word,checkPair,.stop true,fun _ => ⟨fun _ => noPair l,fun _ => rfl⟩⟩⟩

theorem law (k : Nat) (P : Policy) :
    (Possible k P ↔ k<2 ∨ Testable P) ∧
    (Possible k P ↔ ∃ S, Printed k P S) ∧
    (Testable P ↔ Testable (Splits P)) ∧
    (Testable P ↔ ∃ d, 0<d ∧ Uniform P d) ∧
    (∀ B, Short (Splits P) B → Short P (common B)) := by
  exact ⟨answer,printed,byAnyTree.trans (splitsLaw.symm.trans byAnyTree.symm),
    byAnyTree.trans uniformLaw,fun _ => recover⟩

#print axioms answer
#print axioms law
end HistoryBinary
end Envelope

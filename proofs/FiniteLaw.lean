import FiniteBasis
namespace Envelope
namespace HistoryFinite
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis Transcript

def Testable (P : Policy) :=
  ∃ (X : Type) (test : X → Word → Prop) (A : Tree X Bool Bool), Correct test P A

theorem byAnyTree : Testable P ↔ Bounded P := by
  constructor
  · rintro ⟨X,test,A,t⟩
    obtain ⟨S,_,_,h⟩ := extract (positivePath t)
    exact ⟨_,shortOfList h.1⟩
  rintro ⟨B,s⟩
  obtain ⟨A,c,_⟩ := runPlan (withBudget s)
  exact ⟨_,_,_,c⟩

theorem testList : (∃ S, Implies (listed S) P) ↔ Bounded P :=
  ⟨fun ⟨_,d⟩ => ⟨_,shortOfList d⟩,fun ⟨_,s⟩ => ⟨_,(compress s).1⟩⟩

theorem finiteGen : (∃ S, Part S P ∧ Basis P S) ↔ Bounded P := by
  refine ⟨fun ⟨_,_,b⟩ => ⟨_,shortOfList b.same.1⟩,?_⟩
  rintro ⟨_,s⟩
  obtain ⟨S,_,p,b⟩ := withBudget s
  exact ⟨S,p,b⟩

theorem finiteCert : (∃ n, Certified P n) ↔ Bounded P := by
  constructor
  · rintro ⟨_,c⟩
    obtain ⟨S,_,_,b⟩ := reduce c
    exact ⟨_,shortOfList b.same.1⟩
  rintro ⟨_,s⟩
  exact ⟨_,certTree (runPlan (withBudget s))⟩

theorem law (P : Policy) :
    (Testable P ↔ Bounded P) ∧ ((∃ n, Certified P n) ↔ Bounded P) ∧
    ((∃ S, Implies (listed S) P) ↔ Bounded P) ∧
    ((∃ S, Part S P ∧ Basis P S) ↔ Bounded P) ∧
    (∀ n, Certified P n ↔ ByTree P n) :=
  ⟨byAnyTree,finiteCert,testList,finiteGen,fun _ => atCost.1.trans atCost.2⟩

#print axioms byAnyTree
#print axioms law
end HistoryFinite
end Envelope

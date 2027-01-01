import FiniteCode
namespace Envelope
namespace HistoryFinite
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis Transcript

def Certified (P : Policy) (n : Nat) :=
  ∃ (X : Type) (test : X → Word → Prop) (qs : List X), qs.length≤n ∧ Certificate test qs P

def ByTree (P : Policy) (n : Nat) :=
  ∃ A, Correct checkPair P A ∧ Limit checkPair A n

def Generated (P : Policy) (n : Nat) :=
  ∃ S, S.length≤n ∧ Part S P ∧ Basis P S

theorem shrink (a : Part S P) (h : Equivalent (listed S) P) :
    Generated P S.length := by
  obtain ⟨T,e,b⟩ := byLength S
  refine ⟨T,e.length_le,fun w p => a w (e.subset p),
    ⟨compose b.same.1 h.1,compose h.2 b.same.2⟩,?_⟩
  exact fun w p r => b.essential w p (compose r h.2)

theorem reduce (c : Certified P n) : Generated P n := by
  obtain ⟨X,test,qs,l,t⟩ := c
  obtain ⟨S,s,p,d⟩ := extract t
  obtain ⟨T,h,a,b⟩ := shrink p d
  exact ⟨T,Nat.le_trans h (Nat.le_trans s l),a,b⟩

theorem runPlan (g : Generated P n) : ByTree P n := by
  obtain ⟨_,l,_,b⟩ := g
  exact (optimal b).mpr l

theorem certTree (t : ByTree P n) : Certified P n := by
  obtain ⟨A,c,l⟩ := t
  exact ⟨Word,checkPair,_,l P,positivePath c⟩

theorem atCost : (Certified P n ↔ Generated P n) ∧ (Generated P n ↔ ByTree P n) :=
  ⟨⟨reduce,fun g => certTree (runPlan g)⟩,⟨runPlan,fun t => reduce (certTree t)⟩⟩

theorem withBudget (s : Short P B) : Generated P (table B B).length := by
  apply reduce
  apply certTree
  exact ⟨_,solve (compress s),fun Q => Nat.le_trans (short _ Q) (List.length_filter_le _ _)⟩

#print axioms shrink
#print axioms atCost
#print axioms withBudget
end HistoryFinite
end Envelope

import FaultPlan
namespace Envelope
namespace HistoryFault
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {f e : Nat} {r : X → Bool} {alt : Word → X → Bool} {A : ReplyCost.Tree X} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryBasis ReplyCost

theorem adaptiveExact (b : Basis P S) :
    (∃ A, Robust checkPair P A f e n) ↔ adaptivePrice S.length f e≤n :=
  ⟨fun ⟨_,t⟩ => adaptiveLower b t,fun p => ⟨_,upper b p⟩⟩

theorem fixedExact (b : Basis P S) :
    (∃ A qs, Robust checkPair P A f e n ∧ Fixed A qs) ↔ fixedPrice S.length f e≤n :=
  ⟨fun ⟨_,_,t,l⟩ => fixedLower b t l,fun p => ⟨_,_,offline b p,scheduled⟩⟩

theorem savings (p f e : Nat) :
    fixedPrice p f e=adaptivePrice p f e+(p-1)*(f+e) := by
  cases p with
  | zero => simp [fixedPrice,adaptivePrice]
  | succ p =>
    simp only [fixedPrice,adaptivePrice,Nat.succ_ne_zero,ite_false,Nat.succ_sub_one,
      Nat.succ_mul,Nat.mul_add,Nat.mul_one]
    omega

theorem law (T : List Word) :
    ∃ S, S.Sublist T ∧ Basis (listed T) S ∧
      ∀ f e n, ((∃ A, Robust checkPair (listed T) A f e n) ↔ adaptivePrice S.length f e≤n) ∧
        ((∃ A qs, Robust checkPair (listed T) A f e n ∧ Fixed A qs) ↔ fixedPrice S.length f e≤n) ∧
        fixedPrice S.length f e=adaptivePrice S.length f e+(S.length-1)*(f+e) := by
  obtain ⟨S,s,b⟩ := byLength T
  exact ⟨S,s,b,fun _ _ _ => ⟨adaptiveExact b,fixedExact b,savings _ _ _⟩⟩

#print axioms adaptiveExact
#print axioms fixedExact
#print axioms savings
#print axioms law
end HistoryFault
end Envelope

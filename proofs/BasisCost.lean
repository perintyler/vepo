import BasisPlan
namespace Envelope
namespace HistoryBasis
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom Transcript

variable {X : Type} {test : X → Word → Prop} {A : Tree X Bool Bool}

theorem solve (h : Equivalent (listed S) P) : Correct checkPair P (plan S) := by
  intro Q
  rw [run]
  have l : Implies Q (listed S) ↔ ∀ w∈S, Implies Q (One w) := localLaw
  exact ⟨fun r => compose (l.mpr r) h.1,fun r => l.mp (compose r h.2)⟩

theorem minimum (b : Basis P S) (e : Equivalent (listed T) P) : S.length≤T.length :=
  budget b (solve e) (short T)

theorem uniqueSize (b : Basis P S) (c : Basis P T) : S.length=T.length :=
  Nat.le_antisymm (minimum b c.same) (minimum c b.same)

theorem used (b : Basis P S) : (trace (reply checkPair (listed S)) (plan S)).length=S.length :=
  Nat.le_antisymm (short S _) (lower b (solve b.same))

theorem optimal (b : Basis P S) :
    (∃ A, Correct checkPair P A ∧ Limit checkPair A n) ↔ S.length≤n :=
  ⟨fun ⟨_,r,l⟩ => budget b r l,fun t =>
    ⟨plan S,solve b.same,fun Q => Nat.le_trans (short S Q) t⟩⟩

theorem anyLibrary (b : Basis P S) :
    (∃ (X : Type) (test : X → Word → Prop) (A : Tree X Bool Bool),
      Correct test P A ∧ Limit test A n) ↔ S.length≤n := by
  constructor
  · rintro ⟨_,_,_,r,l⟩
    exact budget b r l
  intro e
  obtain ⟨A,r,l⟩ := (optimal b).mpr e
  exact ⟨Word,checkPair,A,r,l⟩

#print axioms minimum
#print axioms uniqueSize
#print axioms used
#print axioms optimal
#print axioms anyLibrary
end HistoryBasis
end Envelope

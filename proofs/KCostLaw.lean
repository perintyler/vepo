import KCostReps
namespace Envelope
namespace HistoryKCost
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso

open HistoryBinary

theorem transferPool {A : Transcript.Tree X Bool Bool} :
    Decision k (One (List.range d)) test A ↔ Correct test (Pool k d) A := by
  simp only [Decision,Correct,solvePool]

theorem cost (s : Reps k d S) (n : Nat) :
    (Decision k (One (List.range d)) checkPair (plan S) ∧ Limit checkPair (plan S) S.length) ∧
    ((∃ A, Decision k (One (List.range d)) checkPair A ∧ Limit checkPair A n) ↔ S.length≤n) ∧
    ((∃ (X : Type) (test : X → Word → Prop) (A : Transcript.Tree X Bool Bool),
      Decision k (One (List.range d)) test A ∧ Limit test A n) ↔ S.length≤n) := by
  simp only [transferPool]
  exact ⟨⟨solve (basisOf s).same,short _⟩,optimal (basisOf s),anyLibrary (basisOf s)⟩

theorem zero (h : min k d<2) : Reps k d [] := by
  refine ⟨by simp [Part],by simp,by simp,?_⟩
  intro v p
  have : 2≤width v := mixedLaw.mpr p.1
  have := p.2.1
  omega

theorem single (h : 2≤d) (l : d≤k) : Reps k d [List.range d] := by
  have m := byRange h
  have a : Top k d (List.range d) := ⟨m,by rw [rangeWidth];omega,by simp,by intro;omega⟩
  refine ⟨by simpa [Part] using a,by simp,by simp,?_⟩
  intro v p
  have e : width (List.range d)=width v := a.2.1.trans p.2.1.symm
  have z := normal (w:=v) (by have := widthLe v;have := p.2.2.1;have := p.2.1;omega)
  exact ⟨_,by simp,(forced (toPool a) p ((either m p.1 e).mpr (.inr z))).2⟩

theorem law (k d : Nat) : ∃ S, Reps k d S ∧
    (∀ w∈S, Fits k (members w)) ∧
    Decision k (One (List.range d)) checkPair (plan S) ∧ Limit checkPair (plan S) S.length ∧
    ∀ n, (∃ (X : Type) (test : X → Word → Prop) (A : Transcript.Tree X Bool Bool),
      Decision k (One (List.range d)) test A ∧ Limit test A n) ↔ S.length≤n := by
  obtain ⟨S,s⟩ := existsReps k d
  exact ⟨S,s,fun _ => small s,(cost s 0).1.1,(cost s 0).1.2,fun n => (cost s n).2.2⟩

#print axioms transferPool
#print axioms cost
#print axioms zero
#print axioms single
#print axioms law
end HistoryKCost
end Envelope

import BasisMatch
namespace Envelope
namespace HistoryBasis
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {F f D : Nat → Nat} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom Transcript

theorem pairBasis : Basis pair [left,right] := by
  have e : listed [left,right] = pair := by
    funext w
    simp [listed,pair]
  apply sufficient
  · rw [e]
    exact ⟨includeAll fun _ p => p,includeAll fun _ p => p⟩
  intro w p
  simp only [List.mem_cons,List.not_mem_nil,or_false] at p
  rcases p with rfl|rfl
  · refine ⟨mixedLeft,fun v t => ?_⟩
    have : v=right := by simpa using t
    exact this.symm ▸ separate.2
  refine ⟨mixedRight,fun v t => ?_⟩
  have : v=left := by simpa [show left≠right by decide] using t
  exact this.symm ▸ separate.1

theorem twoQuestions :
    (∃ A, Correct checkPair pair A ∧ Limit checkPair A n) ↔ 2≤n :=
  optimal pairBasis

theorem law (T : List Word) :
    ∃ S, S.Sublist T ∧ Basis (listed T) S ∧
      Correct checkPair (listed T) (plan S) ∧ Limit checkPair (plan S) S.length ∧
      (∀ U, Equivalent (listed U) (listed T) → S.length≤U.length) ∧
      (∀ (X : Type) (test : X → Word → Prop) (A : Tree X Bool Bool),
        Correct test (listed T) A → S.length≤(trace (reply test (listed S)) A).length) := by
  obtain ⟨S,t,b⟩ := byLength T
  exact ⟨S,t,b,solve b.same,short _,fun _ => minimum b,fun _ _ _ => lower b⟩

#print axioms pairBasis
#print axioms twoQuestions
#print axioms law
end HistoryBasis
end Envelope

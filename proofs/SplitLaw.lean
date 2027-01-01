import SplitBasis
namespace Envelope
namespace HistorySplit
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryBinary

def price (d : Nat) := (tests d).length

theorem grows (d : Nat) : d-2≤price d := by
  have s : List.range (d-2)⊆(tests d).map (fun w => w.count 1 - 2) := by
    intro i p
    have t := List.mem_range.mp p
    refine List.mem_map.mpr ⟨word 1 (i+2),large (member.mpr
      ⟨1,i+2,by decide,by omega,by omega,(Nat.coprime_one_left _).gcd_eq_one,rfl⟩),?_⟩
    simp [atOne]
  simpa [price] using List.nodup_range.length_le_of_subset s

theorem onTwo (p : w∈tests d) : width w=2 := by
  by_cases r : d=2
  · have : w=word 1 1 := by simpa [tests,r] using p
    rw [this];decide
  obtain ⟨a,b,h,l,_,_,rfl⟩ := member.mp (by simpa [tests,r] using p : w∈pairs d)
  exact Nat.le_antisymm (smallWidth _ _) (mixedLaw.mpr (both h (by omega)))

theorem one (t : 2≤d) :
    (∃ A, Correct checkPair (One (List.range d)) A ∧ Limit checkPair A n) ↔ 1≤n := by
  have b : Basis (One (List.range d)) [List.range d] := by
    apply HistoryBasis.sufficient
    · have e : listed [List.range d]=One (List.range d) := by
        funext w;simp [listed,HistoryAtom.One]
      rw [e]
      exact ⟨includeAll fun _ p => p,includeAll fun _ p => p⟩
    intro w p
    have : w=List.range d := by simpa using p
    subst w
    exact ⟨byRange t,by simp⟩
  exact optimal b

theorem law (d n : Nat) :
    (Decision 2 (One (List.range d)) checkPair (plan (tests d)) ∧
      Limit checkPair (plan (tests d)) (price d)) ∧
    ((∃ A, Decision 2 (One (List.range d)) checkPair A ∧ Limit checkPair A n) ↔ price d≤n) ∧
    ((∃ (X : Type) (test : X → Word → Prop) (A : Transcript.Tree X Bool Bool),
      Decision 2 (One (List.range d)) test A ∧ Limit test A n) ↔ price d≤n) ∧
    d-2≤price d := by
  simp only [HistoryBinary.transfer]
  exact ⟨⟨solve (basis d).same,short _⟩,optimal (basis d),anyLibrary (basis d),grows d⟩

#print axioms grows
#print axioms onTwo
#print axioms one
#print axioms law
end HistorySplit
end Envelope

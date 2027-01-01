import RefineList
namespace Envelope
namespace HistoryRefine
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryKCost

open HistoryBinary

theorem possibleLaw (a : Above k P) :
    Possible k P ↔ ∃ S, ListAt k P S := by
  constructor
  · intro p
    obtain ⟨S,t,b⟩ := finiteGen.mpr (byAnyTree.mp (atCap.mp p))
    exact ⟨S,listOf a t b⟩
  rintro ⟨S,s⟩
  exact ⟨_,_,_,HistoryBinary.transfer.mpr (solve (toBasis a s).same)⟩

theorem law (a : Above k P) (s : ListAt k P S) (n : Nat) :
    (Decision k P checkPair (plan S) ∧ Limit checkPair (plan S) S.length) ∧
    ((∃ (X : Type) (test : X → Word → Prop) (A : Transcript.Tree X Bool Bool),
      Decision k P test A ∧ Limit test A n) ↔ S.length≤n) := by
  simp only [HistoryBinary.transfer]
  exact ⟨⟨solve (toBasis a s).same,short _⟩,anyLibrary (toBasis a s)⟩

theorem unavoidable (s : Basis (Targets k P) S) (p : v∈S) :
    k≤width v ↔ ∃ u, Main k P u ∧ Profile u v := by
  constructor
  · exact topPeak (maximal s p)
  rintro ⟨u,t,r⟩
  have e := (bothWays t.1.1.1 (necessary s _ p).1).mpr r
  exact Nat.le_trans (Nat.le_of_eq t.1.2.symm) (supportLe e.2)

#print axioms possibleLaw
#print axioms law
#print axioms unavoidable
end HistoryRefine
end Envelope

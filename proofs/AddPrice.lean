import AddLists
namespace Envelope
namespace HistoryAdd
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryRefine

def Budget (P : Policy) (n : Nat) :=
  ∃ (X : Type) (test : X → Word → Prop) (A : Transcript.Tree X Bool Bool),
    Correct test P A ∧ Limit test A n

theorem generated : Budget P n ↔ Generated P n := by
  constructor
  · rintro ⟨X,test,A,h,l⟩
    exact HistoryFinite.reduce ⟨X,test,_,l P,positivePath h⟩
  intro g
  obtain ⟨A,c,l⟩ := runPlan g
  exact ⟨_,_,A,c,l⟩

theorem finiteBudget : Testable P ↔ ∃ n, Budget P n := by
  simp only [generated,Generated]
  rw [byAnyTree,← finiteGen]
  exact ⟨fun ⟨S,p,b⟩ => ⟨S.length,S,Nat.le_refl _,p,b⟩,fun ⟨_,S,_,p,b⟩ => ⟨S,p,b⟩⟩

theorem bound (s : Basis P S) : Budget P n ↔ S.length≤n := anyLibrary s

theorem combine (p : Budget P i) (q : Budget Q j) (l : i+j≤n) :
    Budget (Join P Q) n := by
  obtain ⟨S,a,_,s⟩ := generated.mp p
  obtain ⟨T,b,_,t⟩ := generated.mp q
  refine ⟨_,_,_,solve (unionList s.same t.same),?_⟩
  intro R
  exact Nat.le_trans (short (S++T) R) (by rw [List.length_append];omega)

theorem add (a : Apart P Q) :
    Budget (Join P Q) n ↔ ∃ i j, Budget P i ∧ Budget Q j ∧ i+j≤n := by
  constructor
  · intro r
    obtain ⟨p,q⟩ := finiteJoin.mp (finiteBudget.mpr ⟨n,r⟩)
    obtain ⟨S,c,s⟩ := finiteGen.mpr (byAnyTree.mp p)
    obtain ⟨T,d,t⟩ := finiteGen.mpr (byAnyTree.mp q)
    have z := (appendBasis s t).mpr (fun _ x _ y => a _ (c _ x) _ (d _ y))
    exact ⟨_,_,(bound s).mpr (Nat.le_refl _),(bound t).mpr (Nat.le_refl _),
      by simpa using (bound z).mp r⟩
  exact fun ⟨_,_,p,q,l⟩ => combine p q l

#print axioms generated
#print axioms finiteBudget
#print axioms combine
#print axioms add
end HistoryAdd
end Envelope

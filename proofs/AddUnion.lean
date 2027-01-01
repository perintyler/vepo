import RefineLaw
namespace Envelope
namespace HistoryAdd
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth HistoryInterface HistoryIso HistoryRefine

def Join (P Q : Policy) : Policy := fun w => P w ∨ Q w

def Apart (P Q : Policy) :=
  ∀ u, P u → ∀ v, Q v → ¬Matches u v ∧ ¬Matches v u

theorem joinRule : Implies R (Join P Q) ↔ Implies R P ∧ Implies R Q := by
  constructor
  · intro h
    exact ⟨compose h (includeAll fun _ p => .inl p),compose h (includeAll fun _ p => .inr p)⟩
  rintro ⟨x,y⟩ I H G B l r a b t w (p|q)
  · exact x I H G B l r a b t w p
  exact y I H G B l r a b t w q

theorem unionList (p : Equivalent (listed S) P) (q : Equivalent (listed T) Q) :
    Equivalent (listed (S++T)) (Join P Q) := by
  have e : listed (S++T)=Join (listed S) (listed T) := by
    funext w
    simp [Join,listed]
  rw [e]
  constructor
  · exact joinRule.mpr ⟨compose (includeAll fun _ t => .inl t) p.1,
      compose (includeAll fun _ t => .inr t) q.1⟩
  exact joinRule.mpr ⟨compose (includeAll fun _ t => .inl t) p.2,
    compose (includeAll fun _ t => .inr t) q.2⟩

theorem down (h : Implies P Q) (t : Testable P) : Testable Q := by
  obtain ⟨S,s⟩ := testList.mpr (byAnyTree.mp t)
  exact byAnyTree.mpr (testList.mp ⟨S,compose s h⟩)

theorem finiteJoin : Testable (Join P Q) ↔ Testable P ∧ Testable Q := by
  constructor
  · intro t
    exact ⟨down (includeAll fun _ p => .inl p) t,down (includeAll fun _ p => .inr p) t⟩
  rintro ⟨p,q⟩
  obtain ⟨S,_,s⟩ := finiteGen.mpr (byAnyTree.mp p)
  obtain ⟨T,_,t⟩ := finiteGen.mpr (byAnyTree.mp q)
  exact byAnyTree.mpr (testList.mp ⟨_,(unionList s.same t.same).1⟩)

#print axioms joinRule
#print axioms unionList
#print axioms down
#print axioms finiteJoin
end HistoryAdd
end Envelope

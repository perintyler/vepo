import IfaceWidth
namespace Envelope
namespace HistoryInterface
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth

def Miss (Q P : Policy) (v : Word) :=
  Targets (width v) P v ∧ ¬∃ w, Q w ∧ Matches w v

theorem bySize :
    Within k Q P ↔ ∀ v, Miss Q P v → k<width v := by
  rw [exactLaw]
  constructor
  · rintro h v ⟨⟨m,_,b⟩,z⟩
    exact Nat.lt_of_not_ge fun l => z (h _ ⟨m,l,b⟩)
  rintro h v ⟨m,l,b⟩
  exact Classical.byContradiction fun z =>
    Nat.not_lt_of_ge l (h v ⟨⟨m,Nat.le_refl _,b⟩,z⟩)

theorem existsMiss (n : ¬Implies Q P) : ∃ v, Miss Q P v := by
  apply Classical.byContradiction
  intro z
  apply n
  apply unitLaw.mpr
  apply rawLaw.mpr
  intro v t m
  exact Classical.byContradiction fun h => z ⟨v,self t m (Nat.le_refl _),h⟩

theorem minimum (n : ¬Implies Q P) :
    ∃ v, Miss Q P v ∧ 2≤width v ∧ (∀ k, Within k Q P ↔ k<width v) ∧
      ∀ a∈v, Pass Q v a ∧ ¬Pass P v a := by
  obtain ⟨u,p⟩ := existsMiss n
  obtain ⟨l,⟨v,t,rfl⟩,b⟩ := least (p:=fun i => ∃ w, Miss Q P w ∧ width w=i)
    ⟨_,u,p,rfl⟩
  refine ⟨v,t,mixedLaw.mpr t.1.1,?_,?_⟩
  · intro k
    exact ⟨fun h => bySize.mp h v t,fun h => bySize.mpr fun w q =>
      Nat.lt_of_lt_of_le h (b _ ⟨w,q,rfl⟩)⟩
  exact fun _ a => ⟨(emitted t.1.1 a).mpr t.2,pair t.1 a⟩

#print axioms bySize
#print axioms existsMiss
#print axioms minimum
end HistoryInterface
end Envelope

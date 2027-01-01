import IsoBasis
namespace Envelope
namespace HistoryIso
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {P Q R : Word → Prop} {S T : List Word} {X : Type} {test : X → Word → Prop} {B d k m i j n a b c x y z t : Nat}

open HistoryShape HistoryCover HistoryAtom HistoryBasis HistoryFinite HistoryWidth

def Paired (S T : List Word) :=
  ∀ u∈S, ∃ v, v∈T ∧ Profile u v ∧ ∀ w∈T, Profile u w → w=v

theorem paired (a : Basis P S) (b : Basis P T) : Paired S T := by
  intro u p
  have e := maximal a p
  obtain ⟨v,t,h,z⟩ := uniqueAt b e
  refine ⟨v,t,reverse (necessary b _ t).1 e.1 h,?_⟩
  exact fun w q r => z _ q (reverse e.1 (necessary b _ q).1 r)

theorem bijective (a : Basis P S) (b : Basis P T) :
    ∃ f g : Word → Word, (∀ u∈S, f u∈T ∧ Profile u (f u) ∧ g (f u)=u) ∧
      (∀ v∈T, g v∈S ∧ Profile (g v) v ∧ f (g v)=v) := by
  let f := fun u => if h : u∈S then (paired a b u h).choose else []
  let g := fun v => if h : v∈T then (uniqueAt a (maximal b h)).choose else []
  have left : ∀ u∈S, f u∈T ∧ Profile u (f u) ∧ ∀ w∈T, Profile u w → w=f u := by
    intro u p
    simpa only [f,dite_eq_left p] using (paired a b u p).choose_spec
  have right : ∀ v∈T, g v∈S ∧ Profile (g v) v ∧ ∀ w∈S, Profile w v → w=g v := by
    intro v q
    simpa only [g,dite_eq_left q] using (uniqueAt a (maximal b q)).choose_spec
  refine ⟨f,g,?_,?_⟩
  · intro u p
    obtain ⟨t,h,_⟩ := left u p
    exact ⟨t,h,((right _ t).2.2 u p h).symm⟩
  intro v q
  obtain ⟨t,h,_⟩ := right v q
  exact ⟨t,h,((left _ t).2.2 v q h).symm⟩

theorem law (a : Basis P S) (b : Basis P T) :
    Paired S T ∧ Paired T S ∧
    (∀ v, (∃ U, Basis P U ∧ v∈U) ↔ Peak P v) ∧
    (∀ u v, Mixed u → Mixed v → (Equivalent (One u) (One v) ↔ Profile u v)) :=
  ⟨paired a b,paired b a,fun _ => occurs a,fun _ _ => congruent⟩

#print axioms paired
#print axioms bijective
#print axioms law
end HistoryIso
end Envelope

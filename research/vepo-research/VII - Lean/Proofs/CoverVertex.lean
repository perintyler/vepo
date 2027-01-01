import CoverDefault
namespace Envelope
namespace AdaptiveCover
open Transcript PairOracle Conflicts
variable {Q R X I : Type} {m k e : Nat} {P : I → Nat → Prop} {F : I → Nat → X}

def task (P : I → Nat → Prop) (F : I → Nat → X) (i : Nat) (y : I → X) :=
  ∀ a, P a i → y a=F a i

def VertexCover (m : Nat) (E : Nat → Nat → Prop) (l : Nat) :=
  ∃ xs : Word, xs.Nodup ∧ Classes.Inside m xs ∧ xs.length≤l ∧
    ∀ i, Scalar.privateID m i → ∀ j, Scalar.privateID m j → E i j → i∈xs ∨ j∈xs

theorem compatible (m l : Nat) (P : I → Nat → Prop) (F : I → Nat → X) :
    Default m (task P F) l ↔ VertexCover m (edge P F) l := by
  classical
  constructor
  · rintro ⟨_,y,xs,b,u⟩
    let ys := (PrivateQuery.labels m).filter (fun i => decide (i∈xs))
    have d : ys.Nodup := List.Nodup.sublist List.filter_sublist List.nodup_range'
    have t (i) : i∈ys ↔ Scalar.privateID m i ∧ i∈xs := by
      simp [ys,PrivateQuery.listed,Scalar.privateID]
    have v : ys ⊆ xs := fun _ p => ((t _).mp p).2
    refine ⟨ys,d,fun _ p => ((t _).mp p).1,Nat.le_trans (d.length_le_of_subset v) b,?_⟩
    rintro i p j q ⟨a,h,g,z⟩
    by_cases c : i∈xs
    · exact Or.inl ((t i).mpr ⟨p,c⟩)
    by_cases r : j∈xs
    · exact Or.inr ((t j).mpr ⟨q,r⟩)
    exact False.elim (z ((u i p c a h).symm.trans (u j q r a g)))
  rintro ⟨xs,_,_,b,w⟩
  let live (a : I) (i : Nat) := Scalar.privateID m i ∧ i∉xs ∧ P a i
  let y := fun a => if h : ∃ i, live a i then F a h.choose else F a 0
  refine ⟨fun i _ => ⟨fun a => F a i,fun _ _ => rfl⟩,y,xs,b,?_⟩
  intro i p q a z
  have h : ∃ i, live a i := ⟨i,p,q,z⟩
  simp only [y,dite_eq_left h]
  obtain ⟨s,t,u⟩ := h.choose_spec
  exact Classical.byContradiction fun g =>
    (w _ s i p ⟨a,u,z,g⟩).elim t q

theorem optimum (m : Nat) (P : I → Nat → Prop) (F : I → Nat → X) (e k : Nat) :
    Solve m (Target.observe m) (task P F) e k ↔
    VertexCover m (edge P F) (2*(k-e)) := by
  rw [relational,compatible]

theorem arbitrary (m : Nat) (E : Nat → Nat → Prop) (ir : ∀ i, ¬E i i)
    (sym : ∀ i j, E i j → E j i) (e k : Nat) :
    Solve m (Target.observe m) (task (domain E) answer) e k ↔
    VertexCover m E (2*(k-e)) := by
  rw [optimum,Conflicts.realize ir sym]

#print axioms optimum
#print axioms arbitrary
end AdaptiveCover
end Envelope

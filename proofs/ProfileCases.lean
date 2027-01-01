import ProfileMeet
namespace Shared
namespace Profiles
variable {X : Type} {ts us : List (Mask X)} {s t : Mask X} {x y : X} {F : Family X}

namespace Example

abbrev State := Bool × Bool
abbrev a : Mask State := fun x => x.1=true
abbrev b : Mask State := fun x => x.2=true
abbrev either : Mask State := fun x => a x ∨ b x
def tests := [a,b,either]
def axes : Family State := fun t => t=a ∨ t=b

theorem sufficientAxes (ts : List (Mask State)) : identifies ts axes := by
  intro x y p
  have u := Bool.eq_iff_iff.mpr (p a (Or.inl rfl))
  have v := Bool.eq_iff_iff.mpr (p b (Or.inr rfl))
  have : x=y := Prod.ext u v
  subst y
  exact fun _ _ => Iff.rfl

theorem minimal (ts : List (Mask State)) (u : a∈ts) (v : b∈ts)
    (p : privatePair ts a) (q : privatePair ts b) : least ts axes := by
  refine ⟨?_,sufficientAxes ts,?_⟩
  · rintro _ (rfl|rfl) <;> assumption
  rintro F h g _ (rfl|rfl)
  · exact must ⟨u,p⟩ h g
  exact must ⟨v,q⟩ h g

theorem exactAxes : least tests axes ∧ ¬generates tests axes ∧ ¬closed tests := by
  have p : privatePair tests a := by
    refine ⟨(true,true),(false,true),rfl,by decide,?_⟩
    intro u m n
    simp [tests] at m
    rcases m with rfl|rfl|rfl
    · contradiction
    · decide
    decide
  have q : privatePair tests b := by
    refine ⟨(true,true),(true,false),rfl,by decide,?_⟩
    intro u m n
    simp [tests] at m
    rcases m with rfl|rfl|rfl
    · decide
    · contradiction
    decide
  have h := minimal tests (by simp [tests]) (by simp [tests]) p q
  have d : ¬generates tests axes := by
    intro g
    apply (show ¬either (false,false) by decide)
    apply g either (by simp [tests]) ⟨(true,true),by decide⟩
    rintro _ (rfl|rfl) k
    · exact False.elim ((show ¬a (false,true) by decide) (k _ (by decide)))
    exact False.elim ((show ¬b (true,false) by decide) (k _ (by decide)))
  exact ⟨h,d,fun z => d ((byCore h.1).mpr ((fixedBatch z h.1).mp h.2.1))⟩

abbrev coin : Mask Bool := fun i => i=true
abbrev other : Mask Bool := fun i => i=false

theorem minimaAlone : principal [coin,other] ∧ ¬∃ F, least [coin,other] F := by
  constructor
  · intro t m _
    simp at m
    rcases m with rfl|rfl
    · exact ⟨true,rfl,fun u _ v x w => (show x=true from w).symm ▸ v⟩
    exact ⟨false,rfl,fun u _ v x w => (show x=false from w).symm ▸ v⟩
  rintro ⟨F,h⟩
  have p : identifies [coin,other] (fun t => t=coin) := by
    intro x y r
    have z := Bool.eq_iff_iff.mpr (r coin rfl)
    subst y
    exact fun _ _ => Iff.rfl
  have q : identifies [coin,other] (fun t => t=other) := by
    intro x y r
    have z : x=y := by
      have := r other rfl
      cases x <;> cases y <;> simp_all [other]
    subst y
    exact fun _ _ => Iff.rfl
  have i : same F true false := by
    intro t m
    have r := h.2.2 _ (by rintro _ rfl;simp) p t m
    have s := h.2.2 _ (by rintro _ rfl;simp) q t m
    have e : coin=other := r.symm.trans s
    exact False.elim ((show ¬other true by decide) (e ▸ (show coin true by rfl)))
  exact (show ¬coin false by decide) ((h.2.1 _ _ i coin (by simp [allOf])).mp rfl)

#print axioms exactAxes
#print axioms minimaAlone
end Example
end Profiles
end Shared

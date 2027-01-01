import ClassBudget
namespace Envelope
namespace Classes
open PairOracle FixedLoss
variable {Q R α : Type} {m a b i j k n : Nat} {ps : List Pair} {xs ys : Word} {F : Nat → α}

def Largest (F : Nat → α) (xs : Word) (p : Nat) :=
  Matching F xs p ∧ ∀ q, Matching F xs q → q≤p

theorem existsLargest (d : xs.Nodup) (F : Nat → α) : ∃ p, Largest F xs p := by
  obtain ⟨_,⟨p,t,rfl⟩,b⟩ := least (p:=fun n => ∃ p, Matching F xs p ∧ xs.length-p=n)
    ⟨_,0,.stop,rfl⟩
  refine ⟨p,t,fun q h => ?_⟩
  have := limit t d
  have := limit h d
  have := b _ ⟨q,h,rfl⟩
  omega

theorem best (xs : Word) (F : Nat → α) :
    ∃ y : α, ∀ z : α, need (others xs F y).length 2 ≤ need (others xs F z).length 2 := by
  obtain ⟨_,⟨y,rfl⟩,h⟩ := least (p:=fun n => ∃ y, need (others xs F y).length 2=n)
    ⟨_,F 0,rfl⟩
  exact ⟨y,fun z => h _ ⟨z,rfl⟩⟩

theorem minimize (d : xs.Nodup) (l : Largest F xs n) {y : α}
    (h : ∀ z, need (others xs F y).length 2 ≤ need (others xs F z).length 2) :
    Budget xs F k ↔ min (need (others xs F y).length 2) (packed xs.length n) ≤ k := by
  constructor
  · rintro (⟨z,b⟩|⟨p,t,b⟩)
    · have := h z;omega
    have := limit l.1 d
    have := l.2 _ t
    unfold packed at *
    omega
  intro u
  by_cases z : need (others xs F y).length 2 ≤ k
  · exact .inl ⟨y,z⟩
  exact .inr ⟨n,l.1,by omega⟩

theorem link (m : Nat) (F : Nat → α) (ps : List Pair) :
    Separated m (oracle m) F ps ↔ Work m F (PrivateQuery.labels m) ps := by
  simp only [Separated,Work,PrivateQuery.listed,Scalar.privateID]

theorem optimum (m : Nat) (F : Nat → α) (k : Nat) :
    (∃ qs, Identifies m (Target.observe m) F qs ∧ qs.length≤k) ↔
      Budget (PrivateQuery.labels m) F k := by
  have s : Inside m (PrivateQuery.labels m) := fun _ t => PrivateQuery.listed.mp t
  rw [← dichotomy (xs:=PrivateQuery.labels m) List.nodup_range' s]
  constructor
  · rintro ⟨qs,g,b⟩
    have z := translated (simpler m) _ _ (fun _ t => reduce t) ((distance _ _).mp g)
    exact ⟨_,(link _ _ _).mp z,by simpa using b⟩
  rintro ⟨ps,g,b⟩
  have z := translated (richer m) _ _ (fun a _ => produce m a) ((link _ _ _).mpr g)
  exact ⟨_,(distance _ _).mpr z,by simpa using b⟩

#print axioms optimum
#print axioms minimize
end Classes
end Envelope

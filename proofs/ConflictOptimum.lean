import ConflictBuild
namespace Envelope
namespace Conflicts
open PairOracle FixedLoss
variable {Q R X I : Type} {m i j k n : Nat} {ps : List Pair} {xs ys : Word}
  {E : Nat → Nat → Prop} {D : Nat → Prop}

def must (m : Nat) (E : Nat → Nat → Prop) (xs : Word) (i : Nat) :=
  ∃ j, Scalar.privateID m j ∧ j ∉ xs ∧ E i j

def Budget (m : Nat) (E : Nat → Nat → Prop) (k : Nat) :=
  ∃ xs : Word, xs.Nodup ∧ Classes.Inside m xs ∧ (∀ i, Scalar.privateID m i →
      must m E xs i → i ∈ xs) ∧ ∃ n, Plan E (must m E xs) xs n ∧ n≤k

theorem necessary (h : Work m E (PrivateQuery.labels m) ps) (b : ps.length≤k) :
    Budget m E k := by
  let xs := (PrivateQuery.labels m).filter (fun i => decide (0<hits i ps))
  have mem (i) : i ∈ xs ↔ Scalar.privateID m i ∧ 0<hits i ps := by
    simp [xs,PrivateQuery.listed,Scalar.privateID]
  have u (i) (p : Scalar.privateID m i) (q : must m E xs i) : 2≤hits i ps := by
    obtain ⟨j,r,t,e⟩ := q
    have := h _ (PrivateQuery.listed.mpr p) _ (PrivateQuery.listed.mpr r) e
    have := Guaranteed.meeting ps m i j
    have no : ¬0<hits j ps := fun y => t ((mem _).mpr ⟨r,y⟩)
    omega
  have d : xs.Nodup := List.Nodup.sublist List.filter_sublist List.nodup_range'
  have s : Classes.Inside m xs := fun _ p => ((mem _).mp p).1
  have g : Live m E (must m E xs) xs ps := by
    refine ⟨fun _ p => ((mem _).mp p).2,?_,fun i p => u i (s _ p)⟩
    exact fun i p j q => h _ (PrivateQuery.listed.mpr (s i p)) _ (PrivateQuery.listed.mpr (s j q))
  obtain ⟨n,a,l⟩ := compress d g
  exact ⟨xs,d,s,fun i p q => (mem _).mpr ⟨p,by have := u i p q;omega⟩,
    n,a,Nat.le_trans l b⟩

theorem sufficient (h : Budget m E k) (ir : ∀ i, ¬E i i) (sym : ∀ i j, E i j → E j i) :
    ∃ ps, Work m E (PrivateQuery.labels m) ps ∧ ps.length≤k := by
  obtain ⟨xs,d,s,f,n,u,l⟩ := h
  obtain ⟨ps,⟨_,w,g⟩,b⟩ := build u d s ir
  refine ⟨ps,?_,Nat.le_trans b l⟩
  intro i p j q e
  have v := PrivateQuery.listed.mp p
  have z := PrivateQuery.listed.mp q
  have ne : i≠j := by intro y;subst j;exact ir i e
  by_cases t : j ∈ xs
  · by_cases r : i ∈ xs
    · exact w i r j t e
    rw [gapSymm]
    exact Nat.le_trans (g j t ⟨i,v,r,sym _ _ e⟩) (upper ps z (Ne.symm ne))
  have y : must m E xs i := ⟨j,z,t,e⟩
  exact Nat.le_trans (g i (f i v y) y) (upper ps v ne)

theorem optimum (P : I → Nat → Prop) (F : I → Nat → X) (m k : Nat) :
    (∃ qs, Works m (Target.observe m) P F qs ∧ qs.length≤k) ↔
      Budget m (edge P F) k := by
  rw [transfer]
  refine ⟨fun ⟨_,p,q⟩ => necessary p q,fun h => sufficient h ?_ ?_⟩
  · rintro i ⟨_,_,_,u⟩;exact u rfl
  rintro i j ⟨a,p,q,t⟩
  exact ⟨a,q,p,Ne.symm t⟩

#print axioms optimum
end Conflicts
end Envelope

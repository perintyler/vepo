import Personal
namespace Diagnostic
open Shared Receipts Receipts.Policy Classical
variable {P K C L : Type} {n : Nat} {D : Signal P C} {k : P → K} {t A f g : Mask P}
  {R : Family P} {v w : K → L}
variable {I : Type} {T : I → Mask P}

def Static (D : Signal P C) (k : P → K) (L : Type) (R : Family P) (T : I → Mask P) :=
  ∀ i (v : K → L) j w, R i → R j →
    (∀ q, answer D k i v (T q)=answer D k j w (T q)) → i=j ∧ Agree k (live i) v w

def SeparateByCover (k : P → K) (R : Family P) :=
  ∀ i j, R i → R j → i≠j → ¬(paid k (common i j) i ∧ paid k (common i j) j)

theorem needed (v0 : L) (varied : Variety L) (ok : Static D k L R T) :
    ∀ f, R f → Covered k f T := by
  intro i r x l
  apply Classical.byContradiction
  intro no
  obtain ⟨v1,ne⟩ := varied v0
  let v (_ : K) := v0
  let w (a : K) := if a=k x then v1 else v0
  have a : ∀ q, answer D k i v (T q)=answer D k i w (T q) := by
    intro q
    by_cases h : Clear (T q) i
    · simp only [answer,h,ite_true,Sum.inl.injEq]
      apply labelsEq.mpr
      intro y m
      have z : k y≠k x := fun e => no ⟨q,h,y,m,e⟩
      simp [v,w,z]
    · simp [answer,h]
  have u := (ok i v i w r r a).2 x l
  exact ne (by simpa [v,w] using u.symm)

theorem staticLaw (v0 : L) (varied : Variety L) (sep : SeparateByCover k R) :
    Static D k L R T ↔ ∀ f, R f → Covered k f T := by
  refine ⟨needed v0 varied,?_⟩
  intro cov i v j w a b eq
  have valid : ∀ q, Clear (T q) i ↔ Clear (T q) j := by
    intro q
    have z := eq q
    by_cases s : Clear (T q) i <;> by_cases e : Clear (T q) j <;>
      simp [answer,s,e] at z ⊢
  have same : i=j := by
    apply Classical.byContradiction
    intro ne
    apply sep i j a b ne
    constructor
    · intro x m
      obtain ⟨q,c,y,r,u⟩ := cov i a x m
      exact ⟨y,⟨c y r,(valid q).mp c y r⟩,u⟩
    · intro x m
      obtain ⟨q,c,y,r,u⟩ := cov j b x m
      exact ⟨y,⟨(valid q).mpr c y r,c y r⟩,u⟩
  refine ⟨same,?_⟩
  intro x m
  obtain ⟨q,c,y,r,u⟩ := cov i a x m
  have z := eq q
  simp [answer,c,(valid q).mp c] at z
  rw [← u]
  exact labelsEq.mp z y r

theorem fixedCriterion (D : Signal P C) (v0 : L) (varied : Variety L) :
    SeparateByCover k R ↔ ∀ S, (∀ f, S f → R f) → ∀ T : Unit → Mask P,
      (Static D k L S T ↔ ∀ f, S f → Covered k f T) := by
  constructor
  · intro sep S sub T
    exact staticLaw v0 varied (fun i j a b => sep i j (sub i a) (sub j b))
  · intro z i j a b ne p
    let S : Family P := fun x => x=i ∨ x=j
    have h := (z S (by rintro _ (rfl|rfl); exact a; exact b) (fun _ => common i j)).mpr
    have ci : Clear (common i j) i := fun _ r => r.1
    have cj : Clear (common i j) j := fun _ r => r.2
    have ok : ∀ f, S f → Covered k f (fun _ : Unit => common i j) := by
      rintro _ (rfl|rfl) x l
      · exact ⟨(),ci,p.1 x l⟩
      · exact ⟨(),cj,p.2 x l⟩
    exact ne ((h ok) i (fun _ => v0) j (fun _ => v0) (.inl rfl) (.inr rfl)
      (fun _ => by simp [answer,ci,cj])).1

theorem ordinary (R : Family P) : SeparateByCover id R := by
  intro i j _ _ ne p
  apply ne
  funext x
  apply propext
  constructor
  · intro a
    apply Classical.byContradiction
    intro l
    obtain ⟨y,r,e⟩ := p.2 x l
    exact r.1 ((show y=x from e).symm ▸ a)
  · intro a
    apply Classical.byContradiction
    intro l
    obtain ⟨y,r,e⟩ := p.1 x l
    exact r.2 ((show y=x from e).symm ▸ a)

#print axioms staticLaw
#print axioms fixedCriterion
end Diagnostic

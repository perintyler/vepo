import CutFuse
namespace CutModel

def resolve : List Equation → Option State
  | [] => some ⟨id,fun _ => false⟩
  | e::es => (resolve es).bind fun u => step u e

theorem resolveLaw (es : List Equation) (s : Bits) :
    Range (resolve es) s ↔ Solves es s := by
  induction es with
  | nil =>
    simp only [Solves,resolve,Range]
    constructor
    · simp
    intro _
    refine ⟨_,s,rfl,?_⟩
    funext i
    simp [run]
  | cons e es ih =>
    have h : Solves (e::es) s ↔ Solves es s ∧ Fits e s := by
      simp [Solves,and_comm]
    rw [resolve,h,← ih]
    cases resolve es with
    | none => simp [Range]
    | some u => exact stepLaw u e s

def constraints (fs : List File) : List Equation :=
  (keys fs).filterMap fun p =>
    let d := delta (group fs p)
    if p.1=p.2 ∨ d=0 then none else some ⟨p.1,p.2,decide (0<d)⟩

theorem constraintLaw (fs : List File) (i j : Nat) (b : Bool) :
    Equation.mk i j b ∈ constraints fs ↔ signs fs i j b := by
  rw [constraints,List.mem_filterMap]
  constructor
  · rintro ⟨⟨k,l⟩,m,q⟩
    simp only at q
    split at q
    · contradiction
    rename_i a
    cases q
    exact ⟨m,fun e => a (.inl e),fun e => a (.inr e),rfl⟩
  rintro ⟨h,n,d,rfl⟩
  exact ⟨(i,j),h,by simp [n,d]⟩

theorem solutions (fs : List File) (s : Bits) :
    Range (resolve (constraints fs)) s ↔ Cuts (recode (price fs) s) := by
  rw [resolveLaw,flipLaw]
  constructor
  · exact fun a i j b h => a _ ((constraintLaw fs i j b).mpr h)
  rintro a ⟨i,j,b⟩ h
  exact a _ _ _ ((constraintLaw fs i j b).mp h)

#print axioms solutions
end CutModel

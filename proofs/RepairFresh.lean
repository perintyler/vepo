import RepairUnit
namespace Shared
namespace Schedule
namespace Repair
open Profiles.Linear Deficit
open scoped Classical
variable {X S : Type} {fs gs : List (Feature X)} {p q t : X → Prop} {x : X} {xs : List X} {k : Nat}

def fresh (fs : List (Feature X)) (p : X → Prop) (x : X) :=
  ∃ f, Span fs f ∧ (∀ y, p y → f y=0) ∧ f x≠0

theorem raises :
    onRows (insertRow p x) fs=onRows p fs+1 ↔ fresh fs p x := by
  obtain ⟨m,e⟩ := rows (p:=p) (q:=insertRow p x) (fun _ n => Or.inl n) fs
  have u := upper p x fs
  constructor
  · intro l
    have h : ¬forces fs p (insertRow p x) := fun v => by have := e.mpr v;omega
    simp only [forces,Classical.not_forall] at h
    obtain ⟨f,b,v,y,z,k⟩ := h
    rcases z with t|rfl
    · exact False.elim (k (v _ t))
    exact ⟨_,b,v,k⟩
  rintro ⟨f,b,v,k⟩
  have h : onRows p fs≠onRows (insertRow p x) fs :=
    fun w => k (e.mp w _ b v _ (Or.inr rfl))
  omega

theorem improve (u : ∀ x, p x → q x) (l : onRows p fs<onRows q fs) :
    ∃ x, q x ∧ fresh fs p x := by
  have h := mt (rows u fs).2.mpr (Nat.ne_of_lt l)
  simp only [forces,Classical.not_forall] at h
  obtain ⟨_,m,w,x,v,b⟩ := h
  exact ⟨_,v,_,m,w,b⟩

#print axioms raises
#print axioms improve
end Repair
end Schedule
end Shared

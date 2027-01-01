import Routing
namespace Menus
open Shared
variable {X Y Z I J H A B V : Type} {k l n : Nat}
variable {F G : Mask (Route I J A)}

def Lit (F : Mask (Route I J A)) (j : J) (a : A) := ∃ r, F r ∧ r j=Sum.inl a
def Sel (F : Mask (Route I J A)) (j : J) (i : I) := ∃ r, F r ∧ r j=Sum.inr i
def Used (F : Mask (Route I J A)) (j : J) (i : I) :=
  Sel F j i ∧ ∃ a, ¬Lit F j a

def value (F : Mask (Route I J A)) (x : I → A) (j : J) (a : A) :=
  ∃ y, stage F x y ∧ y j=a

theorem emit (x : I → A) (j : J) (a : A) :
    value F x j a ↔ Lit F j a ∨ ∃ i, Sel F j i ∧ x i=a := by
  constructor
  · rintro ⟨_,⟨r,h,rfl⟩,e⟩
    cases q : r j with
    | inl b =>
      have eq : b=a := by simpa [applyRoute,q] using e
      exact .inl ⟨_,h,eq ▸ q⟩
    | inr i => exact .inr ⟨i,⟨_,h,q⟩,by simpa [applyRoute,q] using e⟩
  · rintro (⟨r,h,e⟩|⟨_,⟨r,h,e⟩,z⟩)
    · exact ⟨_,⟨_,h,rfl⟩,by simp [applyRoute,e]⟩
    · exact ⟨_,⟨_,h,rfl⟩,by simp [applyRoute,e,z]⟩

theorem actual (a : ∃ r, F r) (b : ∃ r, G r) :
    Across (Views J A 1) (stage F) (stage G) ↔
    ∀ x j v, value F x j v ↔ value G x j v := by
  constructor
  · intro h x j v
    have e := h x _ (show Views J A 1 (fun y => [j].map y=[v]) from
      ⟨[j],by simp,[v],rfl⟩)
    simpa [Hit,value] using e
  · rintro h x _ ⟨js,l,t,rfl⟩
    cases js with
    | nil =>
      obtain ⟨r,p⟩ := a
      obtain ⟨s,q⟩ := b
      exact ⟨fun ⟨_,_,e⟩ => ⟨_,⟨s,q,rfl⟩,e⟩,fun ⟨_,_,e⟩ => ⟨_,⟨r,p,rfl⟩,e⟩⟩
    | cons j js =>
      have : js=[] := by simpa using l
      subst js
      constructor
      · rintro ⟨y,p,rfl⟩
        obtain ⟨z,u,e⟩ := (h x j (y j)).mp ⟨_,p,rfl⟩
        exact ⟨z,u,by simp [e]⟩
      · rintro ⟨y,p,rfl⟩
        obtain ⟨z,u,e⟩ := (h x j (y j)).mpr ⟨_,p,rfl⟩
        exact ⟨z,u,by simp [e]⟩

theorem literals (two : ∀ a : A, ∃ b, b≠a) (h : ∀ x j v, value F x j v ↔ value G x j v) :
    Lit F=Lit G := by
  funext j v
  obtain ⟨b,m⟩ := two v
  simpa [emit,m] using h (fun _ => b) j v

theorem sites (two : ∀ a : A, ∃ b, b≠a) (h : ∀ x j v, value F x j v ↔ value G x j v) :
    Used F=Used G := by
  classical
  have l := literals two h
  funext j i
  apply propext
  unfold Used
  rw [l]
  by_cases z : ∃ a, ¬Lit G j a
  · obtain ⟨v,r⟩ := z
    obtain ⟨b,m⟩ := two v
    have p := h (fun x => if x=i then v else b) j v
    rw [emit,emit,l] at p
    have eq (x : I) : (if x=i then v else b)=v ↔ x=i := by split <;> grind
    simp only [r,eq,false_or,exists_eq_right] at p
    rw [p]
  · simp [z]

theorem normalized (two : ∀ a : A, ∃ b, b≠a) (a : ∃ r, F r) (b : ∃ r, G r) :
    Across (Views J A 1) (stage F) (stage G) ↔ Lit F=Lit G ∧ Used F=Used G := by
  rw [actual a b]
  refine ⟨fun h => ⟨literals two h,sites two h⟩,?_⟩
  rintro ⟨e,u⟩ x j v
  rw [emit,emit,e]
  by_cases z : Lit G j v
  · simp [z]
  have same (i : I) : Sel F j i ↔ Sel G j i := by
    have t := congrFun (congrFun u j) i
    unfold Used at t
    rw [e] at t
    simpa [show ∃ a, ¬Lit G j a from ⟨v,z⟩] using t
  simp only [same]
#print axioms normalized
end Menus

import Routing
namespace Menus
namespace Orbit
open Shared
variable {I J A X Y : Type} {k : Nat}

def Sparse (a : A) (k : Nat) (x : I → A) :=
  ∃ js : List I, js.length≤k ∧ ∀ i, i∉js → x i=a

def On (js : List I) (f : (I → A) → Int) :=
  ∀ x y, (∀ i∈js, x i=y i) → f x=f y

inductive Span (k : Nat) : ((I → A) → Int) → Prop where
  | term {js f} : List.length js ≤ k → On js f → Span k f
  | plus {f g} : Span k f → Span k g → Span k (fun x => f x+g x)
  | minus {f g} : Span k f → Span k g → Span k (fun x => f x-g x)

variable {f : (I → A) → Int}

theorem finiteSupport (s : Span k f) : ∃ js, On js f := by
  induction s with
  | term _ h => exact ⟨_,h⟩
  | plus _ _ u v | minus _ _ u v =>
    obtain ⟨js,h⟩ := u
    obtain ⟨is,l⟩ := v
    refine ⟨js++is,fun x y e => ?_⟩
    dsimp only; rw [h x y (fun i m => e i (by simp [m])),l x y (fun i m => e i (by simp [m]))]

open Classical in
noncomputable def setAt (x : I → A) (i : I) (b : A) (j : I) :=
  if j=i then b else x j

theorem stepSpan (s : Span (k+1) f) (i : I) (b c : A) :
    Span k (fun x => f (setAt x i b)-f (setAt x i c)) := by
  classical
  induction s with
  | @term js g n h =>
    by_cases m : i ∈ js
    · apply Span.term (js:=js.erase i) (by rw [List.length_erase_of_mem m]; omega)
      intro x y e
      have z (a : A) : g (setAt x i a)=g (setAt y i a) := by
        apply h
        intro j hj
        by_cases l : j=i
        · simp [setAt,l]
        · simp [setAt,l,e j ((List.mem_erase_of_ne l).mpr hj)]
      dsimp only; rw [z b,z c]
    · have z (x) : g (setAt x i b)=g (setAt x i c) :=
        h _ _ (fun j hj => by
          have t : j≠i := by rintro rfl; contradiction
          simp [setAt,t])
      apply Span.term (js:=[]) (by simp)
      intro x y _
      dsimp only; rw [z x,z y]; simp
  | plus _ _ u v =>
    apply (fun {a b : (I → A) → Int} (h : Span k a) (e : a=b) => (show Span k b from e ▸ h)) (Span.plus u v)
    funext x; dsimp only; omega
  | minus _ _ u v =>
    apply (fun {a b : (I → A) → Int} (h : Span k a) (e : a=b) => (show Span k b from e ▸ h)) (Span.minus u v)
    funext x; dsimp only; omega

theorem constantOfSteps (s : Span k f)
    (h : ∀ x i b c, f (setAt x i b)=f (setAt x i c)) (x y : I → A) : f x=f y := by
  obtain ⟨js,u⟩ := finiteSupport s
  have go (is : List I) : ∃ z, f x=f z ∧ ∀ i∈is, z i=y i := by
    induction is with
    | nil => exact ⟨x,rfl,by simp⟩
    | cons i is ih =>
      obtain ⟨z,e,q⟩ := ih
      have t : setAt z i (z i)=z := by funext j; by_cases a : j=i <;> simp [setAt,a]
      refine ⟨setAt z i (y i),e.trans ?_,?_⟩
      · rw [← h z i (z i),t]
      · intro j m
        by_cases a : j=i
        · simp [setAt,a]
        · simp [setAt,a,q j (by simpa [a] using m)]
  obtain ⟨z,e,q⟩ := go js
  exact e.trans (u z y q)

theorem interpolation {a : A} (s : Span k f)
    (h : ∀ x, Sparse a k x → f x=0) (x : I → A) : f x=0 := by
  have z := h (fun _ => a) ⟨[],by simp,by simp⟩
  induction k generalizing f x with
  | zero =>
    obtain ⟨js,t⟩ : ∃ js : List I, js=[] ∧ On js f := by
      clear h z
      induction s with
      | term n u => exact ⟨_,by simpa using n,u⟩
      | plus _ _ u v | minus _ _ u v =>
        obtain ⟨_,rfl,p⟩ := u
        obtain ⟨_,rfl,q⟩ := v
        exact ⟨[],rfl,fun x y e => by dsimp only; rw [p x y e,q x y e]⟩
    exact (t.2 x _ (by simp [t.1])).trans z
  | succ k ih =>
    apply Eq.trans _ z
    apply constantOfSteps s
    intro y i b c
    have m (v : I → A) (r : Sparse a k v) (d : A) : f (setAt v i d)=0 := by
      obtain ⟨js,l,p⟩ := r
      apply h
      refine ⟨i::js,by simpa using l,?_⟩
      intro j u
      simp at u
      simp [setAt,u.1,p _ u.2]
    have diff := ih (stepSpan s i b c) (by
      intro v r
      rw [m v r b,m v r c]; simp) y (by simp [m (fun _ => a) ⟨[],by simp,by simp⟩])
    omega
#print axioms interpolation
end Orbit
end Menus


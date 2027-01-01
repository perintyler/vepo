import CutJoint
namespace CutModel
namespace Residue
open Flow

abbrev Family := Bits → Prop
abbrev Test := Nat → Bool → Prop

def Allows (T : Family) (A : Test) := ∃ x, T x ∧ ∀ i b, A i b → x i=b
def Possible (T : Family) (i : Nat) (u : Bool) (j : Nat) (v : Bool) :=
  ∃ x, T x ∧ x i=u ∧ x j=v

def Local (T : Family) := ∀ A, Allows T A ↔
    ∀ i u j v, A i u → A j v → Possible T i u j v

def Chart (T : Family) (g : Net) (s : Bits) :=
  ∀ x, T x ↔ ∃ h, MinimumCut g (flipBits s x) h

def translate (s : Bits) (A : Test) : Request := fun p b =>
  ∃ i u, p=.var i ∧ A i u ∧ (s i ^^ u)=b

variable {T : Family} {g : Net} {s : Bits} {f : Energy}

theorem undo (s x : Bits) (i : Nat) (u : Bool) (a : flipBits s x i=(s i ^^ u)) :
    x i=u := by
  have p := congrFun (invert s x) i
  change (s i ^^ flipBits s x i)=x i at p
  rw [a] at p
  simpa using p.symm

theorem pull (c : Chart T g s) (A : Test) :
    Allows T A ↔ Feasible g (translate s A) := by
  constructor
  · rintro ⟨x,m,r⟩
    obtain ⟨h,p⟩ := (c x).mp m
    refine ⟨_,h,p,?_⟩
    rintro _ _ ⟨i,u,rfl,a,rfl⟩
    simp [side,flipBits,r _ _ a]
  rintro ⟨x,h,m,t⟩
  refine ⟨flipBits s x,(c _).mpr ⟨h,by rw [invert];exact m⟩,?_⟩
  intro i b a
  apply undo s
  rw [invert]
  exact t _ _ ⟨i,b,rfl,a,rfl⟩

theorem localChart (c : Chart T g s) : Local T := by
  intro A
  constructor
  · rintro ⟨x,h,a⟩ i u j v p q
    exact ⟨x,h,a _ _ p,a _ _ q⟩
  intro a
  rw [pull c,pairs]
  rintro _ _ _ _ ⟨i,u,rfl,p,rfl⟩ ⟨j,v,rfl,q,rfl⟩
  obtain ⟨x,h,e,b⟩ := a _ _ _ _ p q
  obtain ⟨y,m⟩ := (c _).mp h
  exact ⟨_,y,m,by simp [side,flipBits,e],by simp [side,flipBits,b]⟩

theorem modelChart (a : Models (recode f s) g) : Chart (Best f) g s := by
  intro x
  have z : recode f s (flipBits s x)=f x := by simp [recode,invert]
  constructor
  · intro t
    obtain ⟨h,b⟩ := (a (flipBits s x)).1
    refine ⟨h,?_⟩
    intro y k
    rw [b,z]
    exact Int.le_trans (t _) ((a y).2 k)
  rintro ⟨h,t⟩ y
  obtain ⟨k,b⟩ := (a (flipBits s y)).1
  have v := t (flipBits s y) k
  rw [b,recode,invert] at v
  exact Int.le_trans (z ▸ (a _).2 h) v

theorem localBest (u : Switchable f) : Local (Best f) := by
  obtain ⟨s,g,a⟩ := u
  exact localChart (modelChart a)

#print axioms localBest
end Residue
end CutModel

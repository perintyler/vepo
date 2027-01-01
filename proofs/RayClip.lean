import RayUnpack
namespace Envelope
namespace LiteralTest
namespace Rays
open Menus Winners Copies
variable {I : Nat → Prop} {H G : Row} {T U : Table} {i j n m c D : Nat} {ts : List Item}

variable {xs ys : List Token} {t : Token}

namespace Clip
variable {p q k : Nat}

def V (i : Nat) := i=2 ∨ i=3
def f (p : Nat) : Table
  | 2,0 => some 0
  | 2,1 => some p
  | 3,1 => some 2
  | 3,2 => some 0
  | _,_ => none

def row (p : Nat) : Row := fun i c n => f p i c=some n

theorem bounded (p : Nat) : Bound V (row p) 4 := by
  constructor
  · intro x a;unfold V at a;omega
  intro x c n r
  unfold row f at r
  unfold V
  split at r <;> simp_all <;> omega

theorem validF (p : Nat) : Valid (row p) V (f p) := by
  constructor
  · simp [Reach,row,Option.isSome_iff_exists]
  intro x _ c h
  have t := (shortest h).1
  unfold row at t
  rw [t];rfl

theorem smallF (u : p=1 ∨ p=2) : short (f p) 2 := by
  intro x y n r
  unfold f at r
  split at r <;> simp_all <;> omega

theorem sameOff (p q : Nat) : Off V (row p) (row q) := by
  intro x y a b _
  rcases a with rfl|rfl <;> rcases b with rfl|rfl <;> simp [Reach,row,f]

theorem pass (p q : Nat) (a : 1≤p) (w : Word) (o : Over V w) :
    Improves (closed V (row p)) (closed V (row q)) w := by
  intro c n s
  by_cases b : c=1
  · subst c
    have r : Sum (closed V (row q)) w 2 0 ∧ w.length≤n := by
      induction w generalizing n with
      | nil => exact ⟨rfl,Nat.zero_le _⟩
      | cons x xs ih =>
        obtain ⟨i,j,t,z,rfl⟩ := s
        obtain ⟨k,l⟩ := ih (fun _ m => o _ (by simp [m])) j z
        refine ⟨⟨0,0,?_,k,rfl⟩,?_⟩
        · rcases o x (by simp) with rfl|rfl <;> simp [closed,V,row,f]
        rcases o x (by simp) with rfl|rfl <;> simp [closed,V,row,f] at t <;>
          simp only [List.length_cons] <;> omega
    cases w with
    | nil => exact ⟨1,0,rfl,Or.inr ⟨s.symm,Nat.le_refl _⟩⟩
    | cons _ _ => exact ⟨2,0,r.1,Or.inl (by have := r.2;simp only [List.length_cons] at this;omega)⟩
  have h : Sum (closed V (row q)) w c n := by
    induction w generalizing n with
    | nil => exact s
    | cons x xs ih =>
      obtain ⟨i,j,t,z,rfl⟩ := s
      refine ⟨i,j,?_,ih (fun _ m => o _ (by simp [m])) j z,rfl⟩
      have e : f p x c=f q x c := by unfold f;split <;> simp_all
      simpa only [closed,row,e] using t
  exact ⟨_,_,h,Or.inr ⟨rfl,Nat.le_refl _⟩⟩

theorem pureSame : Pure V (closed V (row 1)) (closed V (row 2)) := by
  intro w o _ c n
  have a := pass 1 2 (by decide) w o
  have b := pass 2 1 (by decide) w o
  exact ⟨transfer a b,transfer b a⟩

#print axioms pureSame
end Clip
end Rays
end LiteralTest
end Envelope

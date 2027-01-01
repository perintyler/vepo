import LiteralParts
namespace Envelope
namespace LiteralTest
namespace Toggle
open Duel Leaves Prune

def V (i : Nat) := i=1
def row (q : Nat) : Row := fun x c n => V x ∧ ((c=0 ∧ n=1) ∨ (c=1 ∧ n=q))

theorem limit (q : Nat) : Bound V (row q) 2 := by
  constructor
  · unfold V;intros;omega
  intro x c n t
  unfold row at t
  exact ⟨t.1,by omega⟩

theorem best (q : Nat) (p : 1≤q) (w : Word) (o : Over V w) : Best (row q) w 0 w.length := by
  induction w with
  | nil =>
    exact ⟨rfl,by intro d k h;simp [Before];omega⟩
  | cons x w ih =>
    obtain ⟨a,b⟩ := ih (fun _ m => o _ (by simp [m]))
    refine ⟨⟨1,w.length,⟨o _ (by simp),Or.inl ⟨rfl,rfl⟩⟩,a,by simp;omega⟩,?_⟩
    rintro d k ⟨i,j,⟨_,e⟩,r,rfl⟩
    have := b d j r
    unfold Before at *
    simp only [List.length_cons]
    omega

theorem closedBest (q : Nat) (w : Word) (o : Over V w) (l : 2≤w.length) :
    Best (closed V (row q)) w 1 0 := by
  have t : Sum (closed V (row q)) w 1 0 := by
    clear l
    induction w with
    | nil => rfl
    | cons x w ih =>
      have i : x=1 := o x (by simp)
      exact ⟨0,0,Or.inr ⟨i,i.symm,rfl⟩,ih (fun _ m => o _ (by simp [m])),rfl⟩
  refine ⟨t,?_⟩
  cases w with
  | nil => simp at l
  | cons x w =>
    rintro d k ⟨i,j,h,_,rfl⟩
    unfold closed row V at h
    unfold Before
    omega

theorem matchBest {H G : Row} {w : Word} {c n : Nat} (a : Best H w c n)
    (b : Best G w c n) : Exact H G w := by
  intro i d
  constructor
  · intro f
    obtain ⟨rfl,rfl⟩ := unique a f
    exact b
  intro f
  obtain ⟨rfl,rfl⟩ := unique b f
  exact a

theorem coarse :
    Off V (row 2) (row 4) ∧ Pure V (row 2) (row 4) ∧
      Pure V (closed V (row 2)) (closed V (row 4)) := by
  refine ⟨?_,fun w o _ => matchBest (best 2 (by decide) w o) (best 4 (by decide) w o),
    fun w o l => matchBest (closedBest _ w o l) (closedBest _ w o l)⟩
  unfold Off V
  intro x y i j d
  omega

#print axioms coarse
end Toggle
end LiteralTest
end Envelope

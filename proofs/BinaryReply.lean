import BinaryScores
namespace Envelope
namespace BinaryQuery
open Copies Cells Pricing SignedFace
variable {m a j x y z i k n : Nat} {w s u v : Word}
open QueryDAG

abbrev Reply := Scalar.Reply
def reply (m a : Nat) (w : Word) : Reply :=
  fun j n => 2 ≤ w.length ∧ Best (data m a) w j n
def totals (m a : Nat) (w : Word) (n : Nat) := ∃ j, reply m a w j n

theorem over (p : Best (data m a) w j n) : Over (vis m) w := by
  intro x t
  obtain ⟨_,h,_⟩ := common p.1 _ t
  exact h

theorem single (a : Nat) (l : vis m x) (b : x ∈ w) (f : ∀ y ∈ w, y=x) :
    Best (data m a) w x 0 := by
  constructor
  · clear b
    induction w with
    | nil => rfl
    | cons y w ih =>
      obtain rfl := f y (by simp)
      exact ⟨0,0,(unit m a).refl _ l,ih (fun _ p => f _ (List.mem_cons_of_mem _ p)),rfl⟩
  intro j n s
  rcases Nat.eq_zero_or_pos n with rfl|e
  · obtain ⟨k,t,z⟩ := site s b
    have := (unit m a).zero x j ((show k=0 by omega) ▸ t)
    exact .inr ⟨rfl,Nat.le_of_eq this⟩
  exact .inl e

theorem mono (a : Nat) (p : Best (data m k) w j n) (l : 2 ≤ w.length)
    (d : ¬Mixed w) : Best (data m a) w j n := by
  obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil w (fun y => by simp [y] at l)
  have y (b) := single b (over p x m) m (fun z r => Classical.byContradiction fun e => d ⟨z,r,x,m,e⟩)
  obtain ⟨rfl,rfl⟩ := unique p (y k)
  exact y a

theorem scalar (m a : Nat) : totals m a = totals m 0 := by
  suffices f : ∀ i j w n, totals m i w n → totals m j w n by
    funext w n
    exact propext ⟨f _ _ _ _,f _ _ _ _⟩
  rintro i j w n ⟨x,l,p⟩
  by_cases d : Mixed w
  · obtain rfl := (scores (over p) d i).2 _ _ p
    obtain ⟨k,b⟩ := (scores (over p) d j).1
    exact ⟨_,l,b⟩
  exact ⟨_,l,mono j p l d⟩

#print axioms scalar
end BinaryQuery
end Envelope

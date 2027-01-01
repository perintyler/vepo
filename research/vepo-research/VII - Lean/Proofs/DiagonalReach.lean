import StrictEndpoint
namespace Envelope
namespace Duel
open Winners Copies
variable {H G : Row} {I : Nat → Prop} {w ids left right : Word} {T U : Table}
  {B i j x y c n : Nat}

namespace Diagonal

def visible (x : Nat) := x=1
def cell (b : Bool) : Row := fun x c n => x=1 ∧ n=1 ∧ (c=0 ∨ b=true ∧ c=1)

theorem cap (b : Bool) : Bound visible (cell b) 2 := by
  refine ⟨fun _ h => by unfold visible at h;omega,?_⟩
  unfold cell visible;intros;omega

theorem fixed (b : Bool) (o : Over visible w) : Best (cell b) w 0 w.length := by
  have aux {c m} (p : Sum (cell b) w c m) : m=w.length := by
    clear o
    induction w generalizing m with
    | nil => exact p
    | cons x w ih =>
      obtain ⟨i,j,⟨_,a,_⟩,q,rfl⟩ := p
      rw [List.length_cons,ih q,a,Nat.add_comm]
  refine ⟨?_,fun _ _ p => .inr ⟨(aux p).symm,Nat.zero_le _⟩⟩
  clear aux
  induction w with
  | nil => rfl
  | cons x w ih =>
    exact ⟨1,w.length,⟨o x (by simp),rfl,.inl rfl⟩,
      ih (fun _ m => o _ (List.mem_cons_of_mem _ m)),by simp;omega⟩

theorem needed : Trials visible (cell true) (cell false) ∧
    ¬ Substitutable visible (cell true) (cell false) := by
  constructor
  · apply (equivalence (cap _) (cap _)).mpr
    intro w o _ c n
    have same (b) : Best (cell b) w c n ↔ c=0 ∧ n=w.length := by
      constructor
      · exact fun p => unique p (fixed b o)
      rintro ⟨rfl,rfl⟩
      exact fixed _ o
    rw [same,same]
  intro s
  have m := reach (cap _) (cap _) s 1 1 rfl rfl
  simp [Reach,cell] at m

#print axioms needed
end Diagonal
end Duel
end Envelope

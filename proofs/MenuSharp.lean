import MenuEquivalence
namespace Envelope
namespace LiteralTest
namespace Menus
namespace Sharp
variable {p q i c n : Nat} {ts : List Item}

def V (i : Nat) := i=0 ∨ i=3

def table (p : Nat) : Row := fun i c n =>
  (i=0 ∧ ((c=1 ∧ n=3) ∨ (c=2 ∧ n=2))) ∨
  (i=3 ∧ ((c=0 ∧ n=1) ∨ (c=1 ∧ n=1+p) ∨ (c=2 ∧ n=6+p)))

theorem bounded (p : Nat) : Bound V (table p) 4 := by
  unfold V table
  constructor <;> intros <;> omega

theorem off (p q : Nat) : Off V (table p) (table q) := by
  unfold Off V Reach table
  intro x y a b d
  constructor <;> rintro ⟨k,t⟩ <;> exact ⟨1,by omega⟩

def better (c : Nat) := if c=3 then 3 else 0

theorem completed (q : Nat) (t : closed V (table p) i c n) :
    ∃ m, closed V (table q) i (better c) m ∧ m≤n := by
  unfold closed V table at *
  unfold better
  split
  · exact ⟨0,by omega⟩
  by_cases a : i=0
  · exact ⟨0,by omega⟩
  exact ⟨1,by omega⟩

theorem cheaper (p q : Nat) (w : Word) (v : Over V w) :
    Improves (closed V (table p)) (closed V (table q)) w := by
  intro c n a
  have r : ∃ m, Sum (closed V (table q)) w (better c) m ∧ m≤n := by
    induction w generalizing n with
    | nil => exact ⟨n,a,Nat.le_refl _⟩
    | cons x xs ih =>
      obtain ⟨j,k,t,s,rfl⟩ := a
      obtain ⟨d,b,l⟩ := completed q t
      obtain ⟨e,f,g⟩ := ih (fun _ m => v _ (by simp [m])) k s
      exact ⟨_,⟨d,e,b,f,rfl⟩,by omega⟩
  obtain ⟨m,t,l⟩ := r
  exact ⟨_,_,t,by unfold Before better;split <;> omega⟩

theorem pureSame (p q : Nat) : Pure V (closed V (table p)) (closed V (table q)) := by
  intro w v _ c n
  have a := cheaper p q w v
  have b := cheaper q p w v
  exact ⟨transfer a b,transfer b a⟩

#print axioms pureSame
end Sharp
end Menus
end LiteralTest
end Envelope

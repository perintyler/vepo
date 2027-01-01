import KernelSinks
namespace Envelope
namespace Kernel
open Copies Binary Length
variable {w : Word} {i j x y z c d m n k : Nat}

variable {A : Matrix}
def Null (A : Matrix) (m : Nat) (w : Word) :=
  ∀ i, i<m → (w.map (A i)).sum = 0

theorem twins (h : Ternary A m d) (a : x<d) (l : i<m) :
    (fee A x (2*i+1) : Int) = 2 + A i x ∧
    (fee A x (2*i+2) : Int) = 2 - A i x := by
  have := h i l x a
  simp only [fee,show (2*i+1-1)/2=i by omega,show (2*i+2-1)/2=i by omega]
  split <;> try omega
  grind

theorem scores (h : Ternary A m d) (o : Over (· < d) w) (l : i<m) :
    (cost (row A d m true) w (d+(2*i+1)) : Int) =
        2*w.length+(w.map (A i)).sum ∧
    (cost (row A d m true) w (d+(2*i+2)) : Int) =
        2*w.length-(w.map (A i)).sum := by
  induction w with
  | nil => simp [cost]
  | cons x w ih =>
    have e := ih (fun _ t => o _ (List.mem_cons_of_mem _ t))
    have a := o x (by simp)
    have z := twins h a l
    unfold cost at *
    simp only [List.map_cons,List.sum_cons,List.length_cons,Int.natCast_add,
      costAt a (show 2*i+1≤2*m by omega),costAt a (show 2*i+2≤2*m by omega)]
    omega

theorem center (A m) (o : Over (· < d) w) :
    cost (row A d m true) w d = 2*w.length := by
  induction w with
  | nil => rfl
  | cons x w ih =>
    have a := o x (by simp)
    have e := ih (fun _ t => o _ (List.mem_cons_of_mem _ t))
    have y := costAt (A:=A) a (Nat.zero_le (2*m))
    change dist _ x _ + cost (row A d m true) w d = 2*(w.length+1)
    simp [fee] at y
    omega

theorem kernel (h : Ternary A m d) (o : Over (· < d) w) :
    Picks (row A d m true) w d ↔ Mixed w ∧ Null A m w := by
  constructor
  · intro t
    refine ⟨varied t,fun i a => ?_⟩
    have f := ((pick t.1).mp t).2
    have g := f _ (viable o (show 2*i+1≤2*m by omega))
    have y := f _ (viable o (show 2*i+2≤2*m by omega))
    have := scores h o a
    have := center A m o
    unfold Before at *
    omega
  rintro ⟨p,t⟩
  have f := viable (A:=A) o (Nat.zero_le (2*m))
  refine (pick (size p)).mpr ⟨f,fun c a => ?_⟩
  obtain ⟨j,l,rfl⟩ := sinks p a
  by_cases e : j=0
  · subst j
    exact .inr ⟨rfl,Nat.le_refl _⟩
  let i := (j-1)/2
  have z : i<m := by unfold i;omega
  have := scores h o z
  have := t i z
  have := center A m o
  rcases (show j=2*i+1 ∨ j=2*i+2 by unfold i;omega) with u|u <;>
    rw [u] <;> unfold Before <;> omega

theorem critical (h : Ternary A m d) :
    ExactTo (· < d) (row A d m true) (row A d m false) n ↔
    ¬∃ w : Word, Over (· < d) w ∧ w.length ≤ n ∧ Mixed w ∧ Null A m w := by
  rw [cut,retainedTo]
  constructor
  · rintro z ⟨w,o,l,t⟩
    exact z w o l d ((kernel h o).mpr t) rfl
  rintro z w o l c t rfl
  exact z ⟨w,o,l,(kernel h o).mp t⟩

theorem fullLaw (h : Ternary A m d) :
    SameTo (· < d) (row A d m true) (row A d m false) n ↔
    ¬∃ w : Word, Over (· < d) w ∧ w.length ≤ n ∧ Mixed w ∧ Null A m w := by
  constructor
  · rintro t ⟨w,o,l,p,f⟩
    have r := Nat.le_trans (size p) l
    exact (critical h).mp ((boundedLaw (bounded A d m _) (bounded A d m _) r).mp t).2
      ⟨w,o,l,p,f⟩
  intro z
  refine sufficesTo ?_ ((critical h).mpr z)
  rw [cut]
  intro x y _ iy
  exact ⟨fun ⟨k,t⟩ => ⟨k,by omega,t⟩,fun ⟨k,t⟩ => ⟨k,t.2⟩⟩

#print axioms kernel
#print axioms fullLaw

end Kernel
end Envelope

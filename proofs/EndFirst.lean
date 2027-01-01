import EndLoss
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

theorem runBits (p : Pattern (List.replicate n true++ms) d w) :
    ∃ u, w=strip n++u ∧ Pattern ms d u := by
  induction n generalizing w with
  | zero => exact ⟨_,rfl,p⟩
  | succ n ih =>
    rw [List.replicate_succ,List.cons_append] at p
    cases p with
    | bit h =>
      obtain ⟨u,rfl,z⟩ := ih h
      exact ⟨_,rfl,z⟩

theorem first (p : Pattern ms d w) (h : 0<d) :
    ∃ xs ys l r, ms=xs++false::ys ∧ w=l++false::r ∧
      Pattern xs 0 l ∧ Pattern ys (d-1) r := by
  induction p with
  | nil => omega
  | short z _ => exact ⟨[],_,[],_,rfl,rfl,.nil,z⟩
  | long z ih =>
    obtain ⟨xs,ys,l,r,rfl,rfl,u,v⟩ := ih h
    exact ⟨false::xs,_,false::false::l,_,rfl,rfl,.long u,v⟩
  | bit z ih =>
    obtain ⟨xs,ys,l,r,rfl,rfl,u,v⟩ := ih h
    exact ⟨true::xs,_,false::true::l,_,rfl,rfl,.bit u,v⟩

theorem maskLength (p : Pattern ms d w) : w.length+d=2*ms.length := by
  induction p <;> simp_all only [List.length_nil,List.length_cons] <;> omega

#print axioms first
end EndTrim

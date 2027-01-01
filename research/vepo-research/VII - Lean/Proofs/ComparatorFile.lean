import ComparatorZeros
namespace Comparator
namespace Literal
variable {m n b k : Nat} {s : List Bool}

abbrev File (m n : Nat) := Grid (List.replicate n m)

def render (m : Nat) : (n : Nat) → File m n → File m n → List Bool
  | 0,_,_ => []
  | n+1,x,y =>
    zeroes x.1.val ++ zeroes y.1.val ++
      (if n=0 then [] else true :: render m n x.2 y.2)

theorem renderLaw (m n : Nat) (x y : File m n) :
    clean (m+1) (render m n x y) ↔ pass (List.replicate n m) y x := by
  induction n with
  | zero =>
    have e := last m 0
    exact iff_of_true (e.mpr (Nat.succ_pos _)) trivial
  | succ n ih =>
    rw [render,together]
    change _ ↔ (x.1.val+y.1.val<m+1 ∧ pass (List.replicate n m) y.2 x.2)
    cases n with
    | zero =>
      rw [ite_eq_left rfl,List.append_nil,last]
      exact ⟨fun p => ⟨p,trivial⟩,And.left⟩
    | succ n =>
      rw [ite_eq_right (Nat.succ_ne_zero _),separate,ih]

theorem reversed (m n : Nat) (x y : File m (n+1)) :
    render m (n+1) x y = zeroes y.1.val ++ zeroes x.1.val ++
      (if n=0 then [] else true :: render m n x.2 y.2) := by
  rw [render,together,together,Nat.add_comm x.1.val]

theorem files (k b : Nat) (x y : Grid (literal k b)) :
    clean (2^b) (render (2^b-1) (2*k) x y) ↔ pass (literal k b) y x := by
  have e := renderLaw (2^b-1) (2*k) x y
  rw [levels] at e
  exact e

theorem fixedFiles (k b : Nat) (bs : List (Grid (literal k b))) :
    (∀ x z, (∀ y∈bs, clean (2^b) (render (2^b-1) (2*k) x y) ↔
      clean (2^b) (render (2^b-1) (2*k) z y)) → x=z) ↔ batch (literal k b) ⊆ bs := by
  rw [← forced]
  constructor
  · intro h x z a
    exact h x z (fun y m => (files k b x y).trans ((a y m).trans (files k b z y).symm))
  intro h x z a
  exact h x z (fun y m => (files k b x y).symm.trans ((a y m).trans (files k b z y)))

#print axioms files
#print axioms fixedFiles
end Literal
end Comparator

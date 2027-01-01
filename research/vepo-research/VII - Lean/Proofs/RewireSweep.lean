import RewireInvariant
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

abbrev Graph := Nat → Nat → Prop
variable {P : Graph → Prop}

inductive Track (I : Nat → Prop) (B : Nat) (P : Graph → Prop) : Graph → Graph → Prop
  | stay {E : Graph} : Box I E B → P E → Track I B P E E
  | move {E F : Graph} {y : Nat} : Box I E B → Box I F B → P E → P F →
      One E F y → Substitutable I (row I E) (row I F) → Track I B P E F
  | join {E F G : Graph} : Track I B P E F → Track I B P F G → Track I B P E G

theorem forget (p : Track I B P E F) : Chain I E F := by
  induction p with
  | stay => exact .refl _
  | move a b _ _ o s => exact future o (cut a) (cut b) s
  | join _ _ a b => exact .join a b

theorem reverse (p : Track I B P E F) : Track I B P F E := by
  induction p with
  | stay a b => exact .stay a b
  | move a b u v o s =>
    refine .move b a v u (fun _ h _ => (o _ h _).symm) ?_
    apply (full (cut b) (cut a) (units _ _) (units _ _)).mpr
    have t := (full (cut a) (cut b) (units _ _) (units _ _)).mp s
    exact fun _ w l i j => (t _ w l i j).symm
  | join _ _ a b => exact .join b a

def takeRows (E F : Graph) (n : Nat) : Graph := fun i j => if i<n then F i j else E i j

theorem sweep (e : Sub E F) (h : Box I F B)
    (v : ∀ G, Sub E G → Sub G F → P G ∧ Pure I (row I E) (row I G)) :
    Track I B P E F := by
  let A := takeRows E F
  have part (n) : Sub E (A n) ∧ Sub (A n) F := by
    unfold A takeRows Sub
    constructor
    · intro i j t;split
      · exact e i j t
      exact t
    intro i j t
    split at t
    · exact t
    exact e i j t
  have box (n) : Box I (A n) B :=
    ⟨h.1,fun i j t => h.2 _ _ ((part n).2 i j t)⟩
  have link (n) := v (A n) (part n).1 (part n).2
  have path (n) : Track I B P E (A n) := by
    induction n with
    | zero =>
      have z : A 0=E := by funext i j;simp [A,takeRows]
      rw [← z]
      exact .stay (box _) (link _).1
    | succ n ih =>
      refine .join ih (.move (y:=n) (box _) (box _) (link _).1 (link _).1 ?_ ?_)
      · intro i p j
        unfold A takeRows
        split <;> split <;> first | exact Iff.rfl | omega
      apply (full (cut (box _)) (cut (box _)) (units _ _) (units _ _)).mpr
      intro w o l c k
      exact ((link n).2 w o l c k).symm.trans ((link (n+1)).2 w o l c k)
  have fin : A B=F := by
    funext i j
    unfold A takeRows
    split
    · rfl
    apply propext
    exact ⟨e i j,fun p => False.elim (by have := (h.2 i j p).1;omega)⟩
  exact fin ▸ path B

#print axioms sweep
end Rewire
end Envelope

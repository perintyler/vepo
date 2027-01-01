import RewireInterval
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

variable {P : Graph → Prop}

inductive Toggles (I : Nat → Prop) (B : Nat) (P : Graph → Prop) : Graph → Graph → Prop
  | stay {E : Graph} : Box I E B → P E → Toggles I B P E E
  | move {E F : Graph} {y z : Nat} : Box I E B → Box I F B → P E → P F →
      E≠F → One E F y → (∀ j, j≠z → (E y j ↔ F y j)) →
      Substitutable I (row I E) (row I F) → Toggles I B P E F
  | back {E F : Graph} : Toggles I B P E F → Toggles I B P F E
  | join {E F G : Graph} : Toggles I B P E F → Toggles I B P F G → Toggles I B P E G

theorem rowsOfEdges (h : Toggles I B P E F) : Track I B P E F := by
  induction h with
  | stay a b => exact .stay a b
  | move a b u v _ o _ s => exact .move a b u v o s
  | back _ ih => exact reverse ih
  | join _ _ a b => exact .join a b

def takeCols (E F : Graph) (n : Nat) : Graph := fun i j => if j<n then F i j else E i j

theorem toggleSweep (o : One E F y) (e : Sub E F) (h : Box I F B)
    (p : Pure I (row I E) (row I F)) (v : ∀ G, Sub G F → P G) :
    Toggles I B P E F := by
  let A := takeCols E F
  have part (n) : Sub E (A n) ∧ Sub (A n) F := by
    unfold A takeCols Sub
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
  have link (n) := between (part n).1 (part n).2 p
  have ok (n) := v (A n) (part n).2
  have path (n) : Toggles I B P E (A n) := by
    induction n with
    | zero =>
      have z : A 0=E := by funext i j;simp [A,takeCols]
      rw [← z]
      exact .stay (box _) (ok _)
    | succ n ih =>
      by_cases u : A n=A (n+1)
      · exact u ▸ ih
      refine .join ih (.move (y:=y) (z:=n) (box _) (box _) (ok _) (ok _) u ?_ ?_ ?_)
      · intro i r j
        simp [A,takeCols,o i r j]
      · intro j a
        unfold A takeCols
        split <;> split <;> first | exact Iff.rfl | omega
      apply (full (cut (box _)) (cut (box _)) (units _ _) (units _ _)).mpr
      intro w r l c k
      exact (link n w r l c k).symm.trans (link (n+1) w r l c k)
  have fin : A B=F := by
    funext i j
    unfold A takeCols
    split
    · rfl
    apply propext
    exact ⟨e i j,fun t => False.elim (by have := (h.2 i j t).2;omega)⟩
  exact fin ▸ path B

#print axioms toggleSweep
end Rewire
end Envelope

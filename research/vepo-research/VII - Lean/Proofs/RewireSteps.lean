import RewireSimple
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

variable {P : Graph → Prop}

inductive Steps (I : Nat → Prop) (B : Nat) (P : Graph → Prop) : Graph → Graph → Nat → Prop
  | stay {E : Graph} : Box I E B → P E → Steps I B P E E 0
  | move {E F : Graph} {y : Nat} : Box I E B → Box I F B → P E → P F →
      One E F y → Substitutable I (row I E) (row I F) → Steps I B P E F 1
  | join {E F G : Graph} {a b : Nat} : Steps I B P E F a → Steps I B P F G b →
      Steps I B P E G (a+b)

theorem uncount (p : Steps I B P E F n) : Track I B P E F := by
  induction p with
  | stay h q => exact .stay h q
  | move a b u v o s => exact .move a b u v o s
  | join _ _ a b => exact .join a b

theorem turn (p : Steps I B P E F n) : Steps I B P F E n := by
  induction p with
  | stay a b => exact .stay a b
  | move a b u v o s =>
    refine .move b a v u (fun _ h _ => (o _ h _).symm) ?_
    apply (full (cut b) (cut a) (units _ _) (units _ _)).mpr
    have t := (full (cut a) (cut b) (units _ _) (units _ _)).mp s
    exact fun _ w l i j => (t _ w l i j).symm
  | join _ _ a b => rw [Nat.add_comm];exact .join b a


theorem countSweep (e : Sub E F) (h : Box I F B)
    (stop : ∀ i j, F i j → d≤i → E i j)
    (v : ∀ G, Sub E G → Sub G F → P G ∧ Pure I (row I E) (row I G)) :
    Steps I B P E F d := by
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
  have path (n) : Steps I B P E (A n) n := by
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
  have fin : A d=F := by
    funext i j
    unfold A takeRows
    split
    · rfl
    apply propext
    exact ⟨e i j,fun p => stop i j p (by omega)⟩
  exact fin ▸ path d


#print axioms countSweep
end Rewire
end Envelope

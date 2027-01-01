import RewirePinned
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}

inductive Chain (I : Nat → Prop) : (Nat → Nat → Prop) → (Nat → Nat → Prop) → Prop
  | refl (E : Nat → Nat → Prop) : Chain I E E
  | step {E F : Nat → Nat → Prop} {y : Nat} : One E F y → Pure I (row I E) (row I F) → Chain I E F
  | join {E F G : Nat → Nat → Prop} : Chain I E F → Chain I F G → Chain I E G

theorem future (o : One E F y)
    (s : Bound I (row I E) B) (t : Bound I (row I F) B)
    (q : Substitutable I (row I E) (row I F)) : Chain I E F :=
  .step o ((full s t (units _ _) (units _ _)).mp q)

theorem preserve (h : Chain I E F) (v : Over I w) (l : 2≤w.length)
    (p : Best (row I E) w c n) (u : x∈w) (a : Near E x c b) :
    Best (row I F) w c n ∧ Near F x c b := by
  induction h with
  | refl => exact ⟨p,a⟩
  | step o q =>
    have t := (q _ v l c n).mp p
    obtain ⟨k,f,g⟩ := single o p t u
    have z := Nat.le_antisymm (f.2 _ a.1) (a.2 _ f.1)
    exact ⟨t,z ▸ g⟩
  | join _ _ ih il =>
    obtain ⟨r,s⟩ := ih p a
    exact il r s

#print axioms future
#print axioms preserve
end Rewire
end Envelope

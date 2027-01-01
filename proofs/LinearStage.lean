import LinearMarked
namespace Envelope
namespace Rewire
namespace Linear
variable {E F G D : Graph} {I P Q A C : Nat → Prop} {w : Word}
  {x y i j k d n a b c B t : Nat}

def core (I : Nat → Prop) (E F : Graph) (B : Nat) (P Q : Nat → Prop) :=
  union (Layer E B I P) (Layer F (2*B) I Q)

def stage (I : Nat → Prop) (E F : Graph) (B : Nat) (P Q : Nat → Prop) (t : Nat) :=
  union (core I E F B P Q) (Layer E (3*B) (Hit I E t) (fun j => j=t))

abbrev Both (E F : Graph) := DAG E ∧ DAG F

def Via (I : Nat → Prop) (E F : Graph) (t i j n : Nat) :=
  ∃ q m k, Hit I E t q ∧ Fast (Both E F) E i q m ∧ Fast (Both E F) F i q m ∧
    Fast (Both E F) E q j k ∧ n=m+k

structure Arrive (I : Nat → Prop) (E F : Graph) (B : Nat) (Q : Nat → Prop)
    (t i y n : Nat) : Prop where
  old : y<B → (I y ∨ ¬Q y) → Fast (Both E F) E i y n
  new : y<B → (I y ∨ Q y) → Fast (Both E F) F i y n
  first : ∀ j<B, y=B+j → Fast (Both E F) E i j n
  second : ∀ j<B, y=2*B+j → Fast (Both E F) F i j n
  third : ∀ j<B, y=3*B+j → Via I E F t i j n

theorem low (l : y<B) (a : (I y ∨ ¬Q y) → Fast (Both E F) E i y n)
    (b : (I y ∨ Q y) → Fast (Both E F) F i y n) : Arrive I E F B Q t i y n :=
  ⟨fun _ => a,fun _ => b,by intros;omega,by intros;omega,by intros;omega⟩

theorem first (l : j<B) (h : Fast (Both E F) E i j n) : Arrive I E F B Q t i (B+j) n :=
  ⟨by intros;omega,by intros;omega,fun k _ e => (Nat.add_left_cancel e) ▸ h,
    by intros;omega,by intros;omega⟩

theorem second (l : j<B) (h : Fast (Both E F) F i j n) : Arrive I E F B Q t i (2*B+j) n :=
  ⟨by intros;omega,by intros;omega,by intros;omega,
    fun k _ e => (Nat.add_left_cancel e) ▸ h,by intros;omega⟩

theorem third (l : j<B) (h : Via I E F t i j n) : Arrive I E F B Q t i (3*B+j) n :=
  ⟨by intros;omega,by intros;omega,by intros;omega,by intros;omega,
    fun k _ e => (Nat.add_left_cancel e) ▸ h⟩

variable {K : Prop}
theorem here : Fast K E i i 0 := ⟨0,.self _,by omega,by intros;omega⟩
theorem one (e : E x y) : Fast K E x y 1 := ⟨1,.step e (.self _),by omega,by intros;omega⟩

theorem viaStep (h : Via I E F t i x n) (e : E x y) : Via I E F t i y (n+1) := by
  obtain ⟨q,m,k,s,a,b,g,rfl⟩ := h
  exact ⟨q,m,k+1,s,a,b,compose g (one e),by omega⟩

theorem viaEnd (h : Match I E F B) (u : Via I E F t i t n) :
    Fast (Both E F) E i t n ∧ Fast (Both E F) F i t n := by
  obtain ⟨q,m,k,s,a,b,g,rfl⟩ := u
  exact ⟨compose a g,compose b (cross h (fun z => z.1) s g)⟩

#print axioms viaEnd
end Linear
end Rewire
end Envelope

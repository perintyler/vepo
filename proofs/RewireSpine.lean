import RewireMarks
namespace Envelope
namespace Rewire
variable {E F G : Nat → Nat → Prop} {I : Nat → Prop}
  {x y c n a b B : Nat} {w : Word}
variable {L i j d : Nat} {M : Nat → Nat → Nat → Prop}

def slot (B i a : Nat) := i+B*a
def pool (B L : Nat) := B+B*L

inductive Spine (I : Nat → Prop) (M : Nat → Nat → Nat → Prop) (B L : Nat) : Nat → Nat → Prop
  | next {i a : Nat} : I i → a<L → Spine I M B L (slot B i a) (slot B i (a+1))
  | exit {i a j : Nat} : M i j (a+1) → Spine I M B L (slot B i a) j

structure Book (I : Nat → Prop) (E : Nat → Nat → Prop)
    (M : Nat → Nat → Nat → Prop) (B L : Nat) : Prop where
  box : Box I E B
  marks : ∀ i j n, M i j n ↔ Marks I E i j n
  limit : ∀ i j n, M i j n → n≤L

theorem slotLt (h : i<B) (a : n≤L) : slot B i n < pool B L := by
  have := Nat.mul_le_mul_left B a
  unfold slot pool;omega

theorem slotLaw (h : i<B) (a : Nat) : slot B i a % B=i ∧ slot B i a / B=a := by
  unfold slot
  rw [Nat.add_mul_mod_self_left,Nat.mod_eq_of_lt h,Nat.add_mul_div_left _ _ (by omega),
    Nat.div_eq_of_lt h,Nat.zero_add]
  exact ⟨rfl,rfl⟩

theorem spineBox (h : Book I E M B L) : Box I (Spine I M B L) (pool B L) := by
  constructor
  · intro i p;exact Nat.lt_of_lt_of_le (h.box.1 _ p) (Nat.le_add_right _ _)
  intro i j t
  cases t with
  | next v u =>
    exact ⟨slotLt (h.box.1 _ v) (by omega),slotLt (h.box.1 _ v) (by omega)⟩
  | exit p =>
    obtain ⟨_,a,b⟩ := boundedMark h.box ((h.marks _ _ _).mp p)
    have := h.limit _ _ _ p
    exact ⟨slotLt a (by omega),Nat.lt_of_lt_of_le b (Nat.le_add_right _ _)⟩

theorem spinePath (M : Nat → Nat → Nat → Prop) (B : Nat) (v : I i) (a : n≤L) :
    Route (Spine I M B L) i (slot B i n) n := by
  induction n with
  | zero => simpa [slot] using Route.self (E:=Spine I M B L) i
  | succ n ih =>
    exact append (ih (by omega)) (.step (.next v a) (.self _))

theorem direct (h : Book I E M B L) (a : M i j n) :
    Route (Spine I M B L) i j n := by
  have p := (h.marks _ _ _).mp a
  cases n with
  | zero =>
    have y : i=j := by have := p.2.1;cases this;rfl
    subst j;exact .self _
  | succ n =>
    have v := (boundedMark h.box p).1
    have := h.limit _ _ _ a
    exact append (spinePath M B v (by omega : n≤L)) (.step (.exit a) (.self _))

#print axioms direct
end Rewire
end Envelope

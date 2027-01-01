import EndContours
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

variable {q g : Nat}

theorem belowJoin {u' v' : Word} (l : Below u v) (r : Below u' v') :
    Below (u++u') (v++v') := by
  induction u generalizing v with
  | nil => cases v <;> simp [Below] at l ⊢;exact r
  | cons x u ih =>
    cases v with
    | nil => contradiction
    | cons y v => exact ⟨l.1,ih l.2⟩

theorem selfBelow (v : Word) : Below v v := by
  induction v <;> simp_all [Below]

theorem takeMeet (l : Below w u) (r : Below w v) : Below w (meet u v) := by
  induction w generalizing u v with
  | nil => cases u <;> cases v <;> simp [meet,Below] at *
  | cons x w ih =>
    cases u with
    | nil => contradiction
    | cons y u =>
      cases v with
      | nil => contradiction
      | cons z v =>
        exact ⟨fun h => by rw [l.1 h,r.1 h];rfl,ih l.2 r.2⟩

abbrev relation (ms : Word) (q : Nat) := explain ms (2*q) (2*q) (2*q)

theorem instanceMask (h : relation ms q w i j) :
    ∃ d v, i+d+j=2*q ∧ Pattern ms d v ∧ Below w (place q i j v) := by
  obtain ⟨d,u,b,p,rfl⟩ := h
  obtain ⟨v,y,z⟩ := patterns.mp p
  refine ⟨_,_,b,y,?_⟩
  rw [show 2*(2*q)=4*q by omega]
  exact belowJoin (belowJoin (selfBelow _) z) (selfBelow _)

abbrev base (ms : Word) (q : Nat) := overlap q (standard ms) (standard ms)

theorem baseBelow (l : relation ms q w 0 (2*q)) (r : relation ms q w (2*q) 0) :
    Below w (base ms q) := by
  obtain ⟨d,v,b,p,z⟩ := instanceMask l
  obtain ⟨k,u,t,m,y⟩ := instanceMask r
  rw [show d=0 by omega] at p
  rw [show k=0 by omega] at m
  rw [only p,place,show 4*q-2*q=2*q by omega] at z
  rw [only m,place,show 4*q-2*q=2*q by omega] at y
  exact takeMeet y z

#print axioms baseBelow
end EndTrim

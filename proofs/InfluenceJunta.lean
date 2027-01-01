import InfluenceEdges
namespace Multilinear
namespace Influence
variable {i j n k d p q : Nat} {f g : Signal} {x s : Word}

def active (n : Nat) (f : Signal) (i : Nat) :=
  decide (0<mass (n-1) (change i f))

def tally (a : Nat → Bool) : Nat → Nat
  | 0 => 0
  | i+1 => tally a i+(a i).toNat

theorem alive : 0<mass n f ↔ live n f := by
  induction n generalizing f with
  | zero => simp [mass,live];grind
  | succ n ih =>
    rw [mass,Nat.add_pos_iff_pos_or_pos,ih,ih]
    constructor
    · rintro (⟨x,m,g⟩|⟨x,m,g⟩)
      · exact ⟨false::x,by simp [m],g⟩
      · exact ⟨true::x,by simp [m],g⟩
    rintro ⟨x,m,g⟩
    cases x with
    | nil => simp at m
    | cons b x =>
      cases b
      · exact Or.inl ⟨x,by simpa using m,g⟩
      exact Or.inr ⟨x,by simpa using m,g⟩

theorem contribution (a : degreeLE (n+1) (d+1) f) (r : k≤n+1) :
    tally (active (n+1) f) k*2^n ≤ 2^d*edges (n+1) f k := by
  induction k with
  | zero => simp [edges,tally]
  | succ k ih =>
    rw [tally,edges,Nat.add_mul,Nat.mul_add]
    apply Nat.add_le_add (ih (by omega))
    unfold active
    by_cases e : 0<mass n (change k f)
    · simpa [e] using lower (reduce (i:=k) a (by omega)) (alive.mp e)
    simp [e]

theorem junta (a : degreeLE n d f) (h : binary n f) :
    tally (active n f) n≤d*2^(d-1) := by
  cases n with
  | zero => simp [tally]
  | succ n =>
    have v := totalEdges a h
    cases d with
    | zero =>
      have t (k) (l : k≤n+1) (g : edges (n+1) f k=0) :
          tally (active (n+1) f) k=0 := by
        induction k with
        | zero => rfl
        | succ k ih =>
          rw [edges,Nat.add_eq_zero_iff] at g
          simp only [Nat.add_sub_cancel] at g
          simp [tally,ih (by omega) g.1,active,g.2]
      rw [t (n+1) (Nat.le_refl _) (by omega)]
      exact Nat.zero_le _
    | succ d =>
      rw [Nat.pow_succ,← Nat.mul_assoc,Nat.mul_comm _ 2] at v
      have z := Nat.le_of_mul_le_mul_left v (by decide)
      apply Nat.le_of_mul_le_mul_right _ (Nat.two_pow_pos n)
      rw [Nat.add_sub_cancel,Nat.mul_comm (d+1),Nat.mul_assoc]
      exact Nat.le_trans (contribution a (Nat.le_refl _)) (Nat.mul_le_mul_left _ z)

#print axioms junta
end Influence
end Multilinear

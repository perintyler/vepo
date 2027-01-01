import InfluenceBound
namespace Multilinear
namespace Influence
variable {i j n k d p q : Nat} {f g : Signal} {x s : Word}

def mass : Nat → Signal → Nat
  | 0,f => if f []=0 then 0 else 1
  | n+1,f => mass n (branch f false)+mass n (branch f true)

def live (n : Nat) (f : Signal) := ∃ x : Word, x.length=n ∧ f x≠0

theorem massEqual (h : ∀ x : Word, x.length=n → f x=g x) : mass n f=mass n g := by
  induction n generalizing f g with
  | zero => simp [mass,h [] rfl]
  | succ n ih =>
    have u (b) := ih (f:=branch f b) (g:=branch g b) (fun x p => h _ (by simp [p]))
    rw [mass,mass,u,u]

theorem subMass (f g : Signal) (n : Nat) :
    mass n (fun x => f x-g x)≤mass n f+mass n g := by
  induction n generalizing f g with
  | zero =>
    simp only [mass]
    split <;> split <;> split <;> grind
  | succ n ih =>
    have l := ih (branch f false) (branch g false)
    have r := ih (branch f true) (branch g true)
    simp only [mass]
    exact Nat.le_trans (Nat.add_le_add l r) (by omega)

theorem lower (a : degreeLE n d f) (u : live n f) :
    2^n≤2^d * mass n f := by
  induction n generalizing f d with
  | zero =>
    obtain ⟨x,m,b⟩ := u
    obtain rfl := List.eq_nil_of_length_eq_zero m
    simpa [mass,b] using (show 1≤2^d from Nat.two_pow_pos d)
  | succ n ih =>
    by_cases h : live n (delta f)
    · cases d with
      | zero =>
        obtain ⟨x,m,b⟩ := h
        exact False.elim (b (nothing a x m))
      | succ d =>
        have v := ih (f:=delta f) (reduce (i:=0) a (Nat.zero_le _)) h
        have s : mass n (delta f)≤mass (n+1) f := by
          rw [mass.eq_2,Nat.add_comm]
          exact subMass (branch f true) (branch f false) n
        have g := Nat.le_trans v (Nat.mul_le_mul_left _ s)
        rw [Nat.pow_succ,Nat.pow_succ,Nat.mul_right_comm (2^d)]
        exact Nat.mul_le_mul_right 2 g
    have e (x : Word) (m : x.length=n) : branch f false x=branch f true x := by
      have v : delta f x=0 := Classical.byContradiction fun b => h ⟨x,m,b⟩
      unfold delta at v
      unfold branch
      grind
    have r : live n (branch f false) := by
      obtain ⟨x,m,b⟩ := u
      cases x with
      | nil => simp at m
      | cons i x =>
        have l : x.length=n := by simpa using m
        refine ⟨x,l,?_⟩
        cases i
        · exact b
        rw [e x l]
        exact b
    have v := ih (low a) r
    rw [mass,← massEqual e,Nat.mul_add,Nat.pow_succ]
    omega

#print axioms lower
end Influence
end Multilinear

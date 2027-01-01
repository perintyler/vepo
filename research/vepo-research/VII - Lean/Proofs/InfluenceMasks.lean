import InfluenceLink
namespace Multilinear
namespace Influence
variable {i j n k d p q : Nat} {f g : Signal} {x s : Word}

def shift (a : Nat → Bool) (p i : Nat) := a (p+i)

theorem parts (a : Nat → Bool) (p q : Nat) :
    tally a (p+q)=tally a p+tally (shift a p) q := by
  induction q with
  | zero => simp [tally]
  | succ q ih => rw [← Nat.add_assoc,tally,ih,tally.eq_2 (shift a p)];simp [shift,Nat.add_assoc]

theorem heads (a : Nat → Bool) (p : Nat) :
    tally a (p+1)=(a 0).toNat+tally (shift a 1) p := by
  rw [Nat.add_comm,parts];simp [tally]

theorem limited (a : Nat → Bool) (p : Nat) : tally a p≤p := by
  induction p with
  | zero => exact Nat.zero_le _
  | succ p ih => rw [tally];cases a p <;> simp <;> omega

def masks : Nat → (Nat → Bool) → List Word
  | 0,_ => [[]]
  | n+1,a =>
    let tail := masks n (shift a 1)
    tail.map (false::·) ++ if a 0 then tail.map (true::·) else []

theorem maskCount (a : Nat → Bool) (n : Nat) :
    (masks n a).length=2^tally a n := by
  induction n generalizing a with
  | zero => simp [masks,tally]
  | succ n ih =>
    rw [heads,masks]
    cases a 0 <;> simp [ih,Nat.pow_add,Nat.two_mul]

def allowed (a : Nat → Bool) (s : Word) :=
  ∀ x y : Word, s=x++true::y → a x.length=true

theorem allowedMem {a : Nat → Bool} (m : s.length=n) (h : allowed a s) :
    s∈masks n a := by
  induction s generalizing a n with
  | nil => simp only [List.length_nil] at m;subst n;simp [masks]
  | cons b s ih =>
    subst n
    have e : s∈masks s.length (shift a 1) := by
      apply ih rfl
      intro x y w
      have r := h (b::x) y (by rw [List.cons_append,← w])
      simpa [shift,Nat.add_comm] using r
    cases b
    · exact List.mem_append_left _ (List.mem_map_of_mem e)
    have v : a 0=true := h [] s rfl
    simp only [List.length_cons,masks,v,ite_true]
    exact List.mem_append_right _ (List.mem_map_of_mem e)

#print axioms maskCount
end Influence
end Multilinear

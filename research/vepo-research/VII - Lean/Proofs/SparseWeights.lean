import SparseRows
namespace Exterior
namespace Packing
variable {α : Type} {xs us : List α} {ys : List Nat} {ps : Counts.System α}
  {n d i k : Nat}

def support (ys : List Nat) := (ys.filter (· != 0)).length

theorem insertZeros (t : us.Sublist xs) (l : ys.length=us.length) :
    ∃ zs : List Nat, zs.length=xs.length ∧ support zs = support ys ∧ zs.sum=ys.sum ∧
      (∀ z ∈ zs, z=0 ∨ z ∈ ys) ∧
      ∀ f : α → Int, Counts.dot f xs zs = Counts.dot f us ys := by
  induction t generalizing ys with
  | slnil => exact ⟨ys,l,rfl,rfl,fun _ m => .inr m,fun _ => rfl⟩
  | cons x t ih =>
    obtain ⟨zs,e,a,b,v,g⟩ := ih l
    refine ⟨0::zs,by simp [e],by simp [support] at a ⊢;exact a,by simp [b],?_,?_⟩
    · simpa using v
    intro f
    simp [Counts.dot,g]
  | cons_cons x t ih =>
    cases ys with
    | nil => contradiction
    | cons y ys =>
      obtain ⟨zs,e,a,b,v,g⟩ := ih (by simpa using l)
      refine ⟨y::zs,by simp [e],?_,by simp [b],?_,fun f => by rw [Counts.dot,Counts.dot,g]⟩
      · unfold support at *
        rw [List.filter_cons,List.filter_cons]
        split <;> simp [a]
      simp only [List.mem_cons]
      grind

theorem sqMono (h : n≤d) (l : 1 ≤ k) : (sqCap n k).sqrt ≤ (sqCap d k).sqrt := by
  by_cases e : d=0
  · have := Nat.eq_zero_of_le_zero (e ▸ h)
    subst d;subst n;exact Nat.le_refl _
  apply root
  exact Nat.le_trans (Nat.sqrt_le _) (Nat.le_trans
    (Nat.pow_le_pow_left (Nat.mul_le_mul_right _ h) n)
    (Nat.pow_le_pow_right (Nat.mul_pos (by omega) (Nat.mul_pos l l)) h))

def Compact (xs : List α) (ps : Counts.System α) (k : Nat) (zs : List Nat) :=
  let r := min xs.length ps.length
  zs.length=xs.length ∧ support zs ≤ r ∧ zs.sum ≤ cap r k ∧
    ∀ z ∈ zs, z ≤ (sqCap r k).sqrt

theorem sparse (a : Counts.Solves xs ys ps) (b : Counts.Short.Fits xs k ps) (l : 1≤k) :
    ∃ zs, Counts.Solves xs zs ps ∧ Compact xs ps k zs := by
  obtain ⟨us,t,v,zs,f⟩ := reduce a
  have g : Counts.Short.Fits us k ps :=
    fun p m => ⟨(b p m).1,fun _ h => (b p m).2 _ (t.subset h)⟩
  have j := Nat.le_min.mpr ⟨t.length_le,v⟩
  obtain ⟨ws,h,u,r,y⟩ := solve f g l
  obtain ⟨cs,e,o,s,q,w⟩ := insertZeros t u
  refine ⟨cs,fun p m => ?_,e,?_,?_,?_⟩
  · rw [Counts.Holds,w]
    exact h p m
  · rw [o]
    exact Nat.le_trans (List.length_filter_le ..) (by omega)
  · rw [s]
    exact Nat.le_trans r (mono j l)
  intro z m
  rcases q z m with rfl|c
  · omega
  exact Nat.le_trans (y z c) (sqMono j l)

#print axioms sparse
end Packing
end Exterior

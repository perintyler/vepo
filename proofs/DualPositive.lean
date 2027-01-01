import SparseWeights
import DualLaw
namespace Counts
namespace Dual
variable {α : Type} {x : α} {xs : List α} {ps : System α} {p q : Rule α} {ys zs : List Nat}

theorem transfer {us : List α} (t : xs.Perm us) (l : ys.length=xs.length) :
    ∃ zs : List Nat, ys.Perm zs ∧ ∀ f : α → Int, dot f xs ys = dot f us zs := by
  induction t generalizing ys with
  | nil => exact ⟨ys,.refl _,fun _ => rfl⟩
  | cons x e ih =>
    cases ys with
    | nil => contradiction
    | cons y ys =>
      obtain ⟨vs,b,g⟩ := ih (by simpa using l)
      exact ⟨y::vs,b.cons y,fun f => by rw [dot,dot,g]⟩
  | swap x z xs =>
    cases ys with
    | nil => contradiction
    | cons y ys =>
      cases ys with
      | nil => simp at l
      | cons b ys =>
        exact ⟨b::y::ys,.swap ..,fun f => by simp only [dot];omega⟩
  | trans t r ih ij =>
    obtain ⟨vs,b,g⟩ := ih l
    obtain ⟨ws,u,q⟩ := ij (b.length_eq.symm.trans (l.trans t.length_eq))
    exact ⟨ws,b.trans u,fun f => (g f).trans (q f)⟩

theorem positive (h : 1 ≤ dot rhs ps ys) :
    ∃ p qs y zs, ps.Perm (p::qs) ∧ 0<p.demand ∧ 0<y ∧
      ∀ f : Rule α → Int, dot f ps ys = dot f (p::qs) (y::zs) := by
  induction ps generalizing ys with
  | nil => simp [dot] at h
  | cons p ps ih =>
    cases ys with
    | nil => simp [dot] at h
    | cons y ys =>
      by_cases e : 0 < p.demand ∧ 0<y
      · exact ⟨p,ps,y,ys,.refl _,e.1,e.2,fun _ => rfl⟩
      have a : rhs p * y = 0 := by unfold rhs;grind
      rw [dot,a,Int.zero_add] at h
      obtain ⟨q,qs,z,zs,t,r,g,v⟩ := ih h
      refine ⟨q,p::qs,z,y::zs,(t.cons p).trans (.swap ..),r,g,fun f => ?_⟩
      rw [dot,v,dot,dot,dot]
      omega

def Magnitude (xs : List α) (ps : System α) (k : Nat) :=
  ∀ p ∈ ps, ∀ x ∈ xs, (p.coeff x).natAbs ≤ k

theorem nonnegative : 0 ≤ dot rhs ps ys := by
  induction ps generalizing ys with
  | nil => simp [dot]
  | cons p ps ih =>
    cases ys with
    | nil => simp [dot]
    | cons y ys =>
      rw [dot]
      exact Int.add_nonneg (Int.mul_nonneg (Int.natCast_nonneg _) (Int.natCast_nonneg _)) ih

#print axioms positive
end Dual
end Counts

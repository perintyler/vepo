import CopyChoice
namespace CutModel
namespace Transport
open Allocation
variable {vs : List Nat} {es : List Ticket} {s t : Volume}

def covers (vs : List Nat) (es : List Ticket) := ∀ e∈es, e.i∈vs ∧ e.j∈vs
def outside (vs : List Nat) (s t : Volume) := ∀ i, i∉vs → 0≤s i ∧ 0≤t i

theorem nonneg (s : Volume) (x : Bits) (vs : List Nat) (h : ∀ i, 0≤s i) :
    0≤mass s x vs := by
  induction vs with
  | nil => exact Int.le_refl _
  | cons i is ih =>
    have := h i
    rw [mass,part]
    split <;> omega

theorem cuts (a : vs.Nodup) (b : covers vs es) (p : split es s t) :
    hall vs es s t := by
  induction es generalizing s t with
  | nil =>
    intro x y
    have h := nonneg s x vs (fun i => (p i).1)
    have k := nonneg t y vs (fun i => (p i).2)
    rw [slack,forced]
    omega
  | cons e es ih =>
    obtain ⟨u,d,f,g⟩ := p
    obtain ⟨l,r⟩ := b e (by simp)
    intro x y
    have h := ih (fun _ j => b _ (by simp [j])) g x y
    unfold slack at h ⊢
    rw [payMass _ _ _ _ _ a l,payMass _ _ _ _ _ a r] at h
    rw [forced]
    cases m : x e.i <;> cases n : y e.j <;> simp [part,m,n] at h ⊢ <;> omega

theorem blank (s : Volume) (vs : List Nat) : mass s (fun _ => false) vs=0 := by
  induction vs with
  | nil => rfl
  | cons i is ih => simp [mass,part,ih]

#print axioms cuts
end Transport
end CutModel

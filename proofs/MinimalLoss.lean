import CyclicSeats
namespace Windows
open Obstructions
variable {k : Nat} {F : System}

def Minimal (F : System) (k : Nat) (d : Mask) :=
  ¬ F d ∧ ∀ e, ¬ F e → (∀ i, i < k → e i → d i) → ∀ i, i < k → d i → e i

theorem fewer {d e : Mask} (sub : ∀ i, i < k → e i → d i) :
    (Quota.size e k ≤ Quota.size d k) ∧
    (Quota.size d k ≤ Quota.size e k → ∀ i, i < k → d i → e i) := by
  induction k with
  | zero => exact ⟨Nat.le_refl _,fun _ _ l => by omega⟩
  | succ k ih =>
    obtain ⟨l,m⟩ := ih (fun i g => sub i (by omega))
    have u := sub k (by omega)
    rw [Quota.tick,Quota.tick]
    split <;> split
    · exact ⟨by omega,fun _ i h p => by
        by_cases a : i=k
        · subst i; assumption
        exact m (by omega) i (by omega) p⟩
    · grind
    · exact ⟨by omega,fun a => by omega⟩
    · exact ⟨by omega,fun _ i h p => by
        by_cases a : i=k
        · subst i; contradiction
        exact m (by omega) i (by omega) p⟩

theorem minimal {e : Mask} (no : ¬ F e) :
    ∃ d, (∀ i, i < k → d i → e i) ∧ Minimal F k d := by
  let P (n : Nat) := ∃ d, (∀ i, i < k → d i → e i) ∧ ¬ F d ∧ Quota.size d k = n
  obtain ⟨n,⟨d,l,h,rfl⟩,m⟩ := Resident.leastNat (P:=P) (n:=Quota.size e k)
    ⟨e,fun _ _ => id,no,rfl⟩
  exact ⟨d,l,h,fun b a s => (fewer s).2 (m _ ⟨b,fun i g y => l i g (s i g y),a,rfl⟩)⟩

theorem characterization : Simple F k ↔ ∀ d, Minimal F k d → Interval k d := by
  constructor
  · intro h d m
    obtain ⟨e,s,c,b⟩ := h d m.1
    exact fun a i j l g t u v =>
      s i (by omega) (c a i j l g t (m.2 e b s a (by omega) u) (m.2 e b s j t v))
  · intro h e bad
    obtain ⟨d,s,m⟩ := minimal (k:=k) bad
    exact ⟨d,s,h d m,m.1⟩

#print axioms characterization
end Windows

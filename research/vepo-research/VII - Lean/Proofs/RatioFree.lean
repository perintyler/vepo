import RatioBound
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Mean
variable {w : X → Int} {r : Int}

namespace Ratio
variable {a c t s q : Int}

theorem corridor {a c : Int} (l : a≤c) :
    (∃ y, ∀ s, a≤s → s≤c → quarter s y) ↔ 3*c≤5*a := by
  constructor
  · rintro ⟨y,h⟩
    apply Int.le_of_mul_le_mul_right (a:=y.2) _ (h a (Int.le_refl _) l).1
    exact Int.le_trans (h c l (Int.le_refl _)).2.1 (h a (Int.le_refl _) l).2.2
  intro h
  exact ⟨(3*c,4),fun s u v => by simp only [quarter];omega⟩

variable [DecidableEq X]

theorem band (u : Bounded xs k) (b : Nat) :
    xs.length*lo xs.length k b≤gain xs b ∧ gain xs b≤xs.length*hi xs.length b := by
  have p := ranges (b:=b) u
  have l := weaker (fun z m => (p z m).1)
  have h := weaker (fun z m => (p z m).2)
  rw [constant,reportLength,expected] at l
  rw [constant,reportLength,expected] at h
  exact ⟨l,h⟩

theorem free (u : Bounded xs k) (h : 3*hi xs.length b≤5*lo xs.length k b) :
    quarter (gain xs b) (3*(xs.length:Int)*hi xs.length b,4) := by
  obtain ⟨a,c⟩ := band u b
  have := Int.mul_le_mul_of_nonneg_left h (Int.natCast_nonneg xs.length)
  simp only [quarter]
  grind

theorem endpoints (l : xs.length=T) (p : 0<T) (g : ys.length=T)
    (a : gain xs b=T*lo T k b) (c : gain ys b=T*hi T b)
    (u : Bounded xs k) (v : Bounded ys k) :
    (∃ y, quarter (gain xs b) y ∧ quarter (gain ys b) y) ↔ 3*hi T b≤5*lo T k b := by
  constructor
  · rintro ⟨y,h,j⟩
    have w := Int.le_of_mul_le_mul_right (Int.le_trans j.2.1 h.2.2) h.1
    rw [a,c] at w
    apply Int.le_of_mul_le_mul_left (a:=(T:Int)) _ (by omega)
    grind
  intro h
  have w := free u (b:=b) (by rw [l];exact h)
  have z := free v (b:=b) (by rw [g];exact h)
  rw [l] at w
  rw [g] at z
  exact ⟨_,w,z⟩

#print axioms free
#print axioms endpoints
end Ratio
end Mean
end Marginal
end Occupancy

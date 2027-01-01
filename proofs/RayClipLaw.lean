import RaySafe
namespace Envelope
namespace LiteralTest
namespace Rays
open Menus Winners Copies
variable {I : Nat → Prop} {H G : Row} {T U : Table} {i j n m c D : Nat} {ts : List Item}

variable {xs ys : List Token} {t : Token}

namespace Clip
variable {p q k : Nat}

theorem restrict (a : Token.old 2∈xs) (r : run p xs c=some n) : c=0 ∨ c=1 := by
  obtain ⟨us,vs,rfl⟩ := List.append_of_mem a
  unfold run at r
  rw [appendBill,bill,price] at r
  cases e : f p 2 c with
  | none =>
    rw [e] at r
    cases y : bill (price (f p)) us c <;> simp [y,add] at r
  | some m =>
    unfold f at e
    split at e <;> simp_all

theorem tieSafe (u : p=1 ∨ p=2) (v : ∀ t∈xs, clipped t) (l : 2≤xs.length)
    (a : Token.old 2∉xs ∨ ∃ m, run p xs 0=some m) :
    first (run p xs) c ↔ c≠1 ∧ ∃ n, run p xs c=some n ∧
      ∀ d m, d≠1 → run p xs d=some m → Before n c m d := by
  obtain ⟨j,b,g,f⟩ := possible u v
  have better : ∃ d m, d≠1 ∧ run p xs d=some m ∧ (m<j ∨ m=j ∧ d<1) := by
    rcases a with y|⟨k,h⟩
    · obtain ⟨k,e,z⟩ := f y
      exact ⟨_,_,by decide,e,by omega⟩
    have := g _ h
    exact ⟨_,_,by decide,h,by omega⟩
  obtain ⟨d,m,r,t,e⟩ := better
  constructor
  · rintro ⟨n,y,k⟩
    refine ⟨?_,_,y,fun i z _ => k i z⟩
    rintro rfl
    have := k _ _ t
    rw [b] at y
    simp only [Before,Option.some.injEq] at *
    omega
  rintro ⟨_,n,y,k⟩
  refine ⟨n,y,?_⟩
  intro i z h
  by_cases o : i=1
  · subst i
    have := k d m r t
    rw [b] at h
    unfold Before at *
    simp only [Option.some.injEq] at h
    omega
  exact k _ _ o h

theorem forced (u : p=1 ∨ p=2) (v : ∀ t∈xs, clipped t) (a : Token.old 2∈xs)
    (b : run p xs 0=none) : first (run p xs) c ↔ c=1 := by
  constructor
  · rintro ⟨n,y,_⟩
    exact (restrict a y).resolve_left (by rintro rfl;rw [b] at y;contradiction)
  rintro rfl
  obtain ⟨j,t,_⟩ := possible u v
  refine ⟨_,t,?_⟩
  intro i k h
  rcases restrict a h with rfl|rfl
  · rw [b] at h;contradiction
  rw [t] at h
  exact Or.inr ⟨Option.some.inj h,Nat.le_refl _⟩

theorem agreeShort (v : ∀ t∈xs, clipped t) (l : 2≤xs.length) :
    first (run 1 xs) c ↔ first (run 2 xs) c := by
  by_cases a : Token.old 2∉xs ∨ ∃ m, run 1 xs 0=some m
  · have a' := a
    rw [fixed 1 2 (by decide)] at a'
    rw [tieSafe (by decide) v l a,tieSafe (by decide) v l a']
    refine and_congr_right fun e => ?_
    rw [fixed 1 2 e]
    apply exists_congr
    intro n
    refine and_congr_right fun _ => ?_
    exact forall_congr' fun d => forall_congr' fun _ => forall_congr' fun k => by
      rw [fixed 1 2 k]
  have b : Token.old 2∈xs := Classical.byContradiction fun k => a (Or.inl k)
  have z : run 1 xs 0=none := by
    cases e : run 1 xs 0 with
    | none => rfl
    | some k => exact False.elim (a (Or.inr ⟨k,e⟩))
  rw [forced (by decide) v b z,forced (by decide) v b ((fixed 2 1 (by decide) _).trans z)]

#print axioms agreeShort
end Clip
end Rays
end LiteralTest
end Envelope

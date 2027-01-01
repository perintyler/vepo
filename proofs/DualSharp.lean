import DualBound
namespace Counts
namespace Dual
namespace Sharp
open Exterior.Packing
variable {x : Nat} {xs ys : List Nat}

def positiveSum : Rule Nat := ⟨fun _ => 1, 1⟩
def capAt (i : Nat) : Rule Nat := ⟨fun x => if x=i then -1 else 0,0⟩
def family (xs : List Nat) := positiveSum :: xs.map capAt

theorem absent (h : x ∉ xs) :
    dot (column x) (xs.map capAt) ys = 0 := by
  induction xs generalizing ys with
  | nil => rfl
  | cons i xs ih =>
    simp at h
    cases ys with
    | nil => rfl
    | cons y ys =>
      rw [List.map_cons,dot,ih h.2]
      simp [column,capAt,h.1]

theorem needed (e : xs.Nodup)
    (g : ∀ x ∈ xs, 1 ≤ dot (column x) (xs.map capAt) ys) :
    xs.length ≤ support ys := by
  induction xs generalizing ys with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨m,t⟩ := List.nodup_cons.mp e
    have u := g x (by simp)
    cases ys with
    | nil => simp [dot] at u
    | cons y ys =>
      rw [List.map_cons,dot,absent m] at u
      simp [column,capAt] at u
      have h : xs.length ≤ support ys := by
        apply ih t
        intro z k
        have a := g _ (List.mem_cons_of_mem _ k)
        have r : z ≠ x := fun f => m (f ▸ k)
        rw [List.map_cons,dot] at a
        simpa [column,capAt,r] using a
      simp [support,show y≠0 by omega] at h ⊢
      exact h

theorem full (e : xs.Nodup) (a : Solves (family xs) ys (dual xs)) :
    xs.length+1 ≤ support ys := by
  obtain ⟨h,t⟩ := shape.mp a
  cases ys with
  | nil => simp [family,dot] at h
  | cons y ys =>
    have z : dot rhs (xs.map capAt) ys=0 := by
      clear h t e a
      induction xs generalizing ys with
      | nil => rfl
      | cons x xs ih => cases ys <;> simp [dot,rhs,capAt,ih]
    rw [family,dot,z] at h
    simp [rhs,positiveSum] at h
    have n : xs.length ≤ support ys := by
      apply needed e
      intro x m
      have u := t x m
      rw [family,dot] at u
      change 0 ≤ -1 * (y:Int) + _ at u
      omega
    simp [support,show y≠0 by omega] at n ⊢
    exact n

theorem existsFull (e : xs.Nodup) : ∃ ys, Solves (family xs) ys (dual xs) := by
  refine ⟨1::List.replicate xs.length 1,shape.mpr ⟨?_,fun x m => ?_⟩⟩
  · rw [family,dot]
    have := nonnegative (ps:=xs.map capAt) (ys:=List.replicate xs.length 1)
    change 1 ≤ 1 * (1:Int) + _
    omega
  rw [family,dot]
  suffices dot (column x) (xs.map capAt) (List.replicate xs.length 1)=1 by
    rw [this]
    change 0 ≤ -1 * (1:Int) + 1
    decide
  induction xs with
  | nil => contradiction
  | cons z xs ih =>
    obtain ⟨l,b⟩ := List.nodup_cons.mp e
    rw [List.map_cons,List.length_cons,List.replicate_succ,dot]
    rcases List.mem_cons.mp m with rfl|m
    · rw [absent l];simp [column,capAt]
    have r : x≠z := fun f => l (f ▸ m)
    rw [ih b m]
    simp [column,capAt,r]

#print axioms full
#print axioms existsFull
end Sharp
end Dual
end Counts

import LossCapacity
namespace Envelope
namespace FixedLoss
open PairOracle
variable {Q R α : Type} {k e m a b i j n : Nat} {F : Nat → α}

def triangle (x y z : Nat) : Nat → List Pair
  | 0 => []
  | 1 => [(x,y),(z,z)]
  | n+2 => (x,y)::(x,z)::(y,z)::triangle x y z n

theorem cycle (x y z n : Nat) :
    Cover [x,y,z] n (triangle x y z n) ∧
    (triangle x y z n).length = need 3 n := by
  induction n using Nat.strongRecOn with
  | ind n ih =>
    match n with
    | 0 => exact ⟨fun _ _ => Nat.zero_le _,rfl⟩
    | 1 =>
      refine ⟨fun i t => ?_,rfl⟩
      simp only [List.mem_cons,List.not_mem_nil] at t
      simp only [triangle,hits];grind
    | n+2 =>
      obtain ⟨p,r⟩ := ih n (by omega)
      rw [triangle]
      constructor
      · intro i t
        have := p _ t
        simp only [List.mem_cons,List.not_mem_nil] at t
        simp only [hits]
        grind
      simp [r,need]
      omega

theorem two (x y n : Nat) : Cover [x,y] n (List.replicate n (x,y)) := by
  induction n with
  | zero => exact fun _ _ => Nat.zero_le _
  | succ n ih =>
    intro i t
    rw [List.replicate_succ,hits]
    have := ih _ t
    simp only [List.mem_cons,List.not_mem_nil] at t
    grind

def batch (n : Nat) : Word → List Pair
  | [] => []
  | [x] => List.replicate n (x,x)
  | [x,y] => List.replicate n (x,y)
  | [x,y,z] => triangle x y z n
  | x::y::z::u::xs => List.replicate n (x,y) ++ batch n (z::u::xs)

theorem batchLaw (n : Nat) (xs : Word) :
    Cover xs n (batch n xs) ∧ (batch n xs).length = need xs.length n := by
  induction xs using batch.induct with
  | case1 => exact ⟨fun _ h => (List.not_mem_nil h).elim,rfl⟩
  | case2 x =>
    refine ⟨fun i t => two x x n i (by simp at t;simp [t]),?_⟩
    simp [batch,need];omega
  | case3 x y =>
    refine ⟨two x y n,?_⟩
    simp [batch,need];omega
  | case4 x y z => exact cycle x y z n
  | case5 x y z u xs ih =>
    rw [batch]
    constructor
    · intro i t
      rw [add]
      rcases (show i ∈ [x,y] ∨ i ∈ z::u::xs by simpa [or_assoc] using t) with p|p
      · exact Nat.le_trans (two _ _ _ _ p) (Nat.le_add_right _ _)
      exact Nat.le_trans (ih.1 _ p) (Nat.le_add_left _ _)
    rw [List.length_append,List.length_replicate,ih.2]
    simp [need,Nat.add_mul]
    omega

#print axioms batchLaw
end FixedLoss
end Envelope

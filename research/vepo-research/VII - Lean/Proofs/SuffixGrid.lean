import SuffixSharp
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

variable {c : Letter} {vs : List Nat} {n : Nat}

variable {A B : Type}

def grid (xs : List A) (ys : List B) := xs.flatMap fun x => ys.map fun y => (x,y)

theorem sizeGrid (xs : List A) (ys : List B) :
    (grid xs ys).length=xs.length*ys.length := by
  induction xs with
  | nil => simp [grid]
  | cons x xs ih =>
    rw [grid,List.flatMap_cons,List.length_append,List.length_map,
      List.length_cons,Nat.succ_mul,Nat.add_comm]
    rw [grid] at ih
    rw [ih]

theorem pairIn {xs : List A} {ys : List B} {x : A} {y : B} (a : x∈xs) (b : y∈ys) :
    (x,y)∈grid xs ys :=
  List.mem_flatMap.mpr ⟨_,a,List.mem_map.mpr ⟨_,b,rfl⟩⟩

def four (n : Nat) : List Quad :=
  let ps := profiles n
  grid ps (grid ps (grid ps ps))

theorem fourSize (n : Nat) : (four n).length=2^(4*n) := by
  simp only [four,sizeGrid,capacity,← Nat.pow_add]
  congr 1
  omega

def guesses : List Nat → List Bits
  | [] => [fun _ => false]
  | i::is => (grid [false,true] (guesses is)).map fun p k => if k=i then p.1 else p.2 k

theorem guessSize (is : List Nat) : (guesses is).length=2^is.length := by
  induction is with
  | nil => rfl
  | cons i is ih =>
    rw [guesses,List.length_map,sizeGrid,ih,List.length_cons (a:=i),Nat.pow_succ,Nat.mul_comm]
    rfl

theorem guess (is : List Nat) (x : Bits) : ∃ y∈guesses is, ∀ i∈is, y i=x i := by
  induction is with
  | nil => exact ⟨_,List.mem_cons_self,by simp⟩
  | cons i is ih =>
    obtain ⟨y,m,q⟩ := ih
    have h : x i∈[false,true] := by cases x i <;> simp
    refine ⟨_,List.mem_map_of_mem (f:=fun p k => if k=i then p.1 else p.2 k)
      (pairIn h m),?_⟩
    intro j r
    split
    · subst j;rfl
    exact q _ ((List.mem_cons.mp r).resolve_left (by assumption))

#print axioms guess
end Residual
end Alignment
end CutModel

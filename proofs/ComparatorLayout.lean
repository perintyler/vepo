import ComparatorBits
namespace Comparator
namespace Literal
variable {m n b k : Nat} {s : List Bool}

def ends : Nat → Nat
  | 0 => 0
  | k+1 => ends k + 2

theorem twice (k : Nat) : ends k=2*k := by
  induction k with
  | zero => rfl
  | succ k ih => rw [ends,ih,Nat.mul_succ]

abbrev Layout (b k : Nat) := File (2^b-1) (ends k)

def block (b : Nat) (i : Level (2^b-1)) := emit (encode b i.val)

def assigned (b : Nat) (a c : Level (2^b-1)) := block b a ++ true :: block b c

def physical (b : Nat) : (k : Nat) → Layout b k → Layout b k → List Bool
  | 0,_,_ => []
  | k+1,x,y =>
    block b y.1 ++ assigned b x.1 x.2.1 ++ block b y.2.1 ++
      (if k=0 then [] else true :: physical b k x.2.2 y.2.2)

theorem blockLaw (b : Nat) (i : Level (2^b-1)) : block b i=zeroes i.val := by
  have p : i.val<2^b := Nat.lt_of_lt_of_eq i.isLt (levels b)
  rw [block,emitted,realize p]

theorem layout (b k : Nat) (x y : Layout b k) :
    physical b k x y=render (2^b-1) (ends k) x y := by
  induction k with
  | zero => rfl
  | succ k ih =>
    have g : ends k=0 ↔ k=0 := by rw [twice];omega
    rw [physical,assigned,blockLaw,blockLaw,blockLaw,blockLaw,ih]
    refine Eq.trans ?_ (reversed (2^b-1) (ends k+1) x y).symm
    rw [render]
    simp [g,List.append_assoc]

theorem actual (b k : Nat) (x y : Layout b k) :
    clean (2^b) (physical b k x y) ↔ pass (List.replicate (ends k) (2^b-1)) y x := by
  rw [layout]
  have p := renderLaw (2^b-1) (ends k) x y
  rw [levels] at p
  exact p

#print axioms layout
#print axioms actual
end Literal
end Comparator

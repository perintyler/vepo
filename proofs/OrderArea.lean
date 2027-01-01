import OrderAdvance
namespace Envelope
namespace OrderedDepth
open RankedFork
variable {ids w xs ys zs bs : Word} {a b i j x y c n m B d k e T : Nat} {q : Test} {v : Bool}

def mass (xs : Word) := (xs.map width).sum

theorem area : x+mass xs≤finish x xs := by
  induction xs generalizing x with
  | nil => simp [mass,finish]
  | cons a xs ih =>
    change _ ≤ finish (advance x a) xs
    have p := ih (x:=advance x a)
    have r := room (x:=x) (n:=a)
    simp only [mass,List.map_cons,List.sum_cons] at *
    omega

theorem largest (m : n∈xs) : width n≤mass xs := by
  induction xs with
  | nil => contradiction
  | cons a xs ih =>
    simp only [mass,List.map_cons,List.sum_cons] at *
    rcases List.mem_cons.mp m with rfl|t
    · omega
    have := ih t
    omega

theorem moved (q : ∀ a∈xs, width a≤2^k) : finish (x+2^k) xs=finish x xs+2^k := by
  induction xs generalizing x with
  | nil => rfl
  | cons a xs ih =>
    change finish (advance (x+2^k) a) xs=finish (advance x a) xs+2^k
    rw [shift (q _ List.mem_cons_self)]
    exact ih (fun _ v => q _ (List.mem_cons_of_mem _ v))

theorem double (l : finish 0 xs≤2^k) (r : finish 0 ys≤2^k) :
    finish 0 (xs++ys)≤2^(k+1) := by
  have g : ∀ a∈ys, width a≤2^k := by
    intro a m
    have := largest m
    have := area (x:=0) (xs:=ys)
    omega
  have t := moved (x:=0) g
  rw [Nat.zero_add] at t
  rw [whole,Nat.pow_succ]
  have := monotone (xs:=ys) l
  omega

theorem gap : mass [1,2,1]=4 ∧ finish 0 [1,2,1]=5 ∧ finish 0 [2,1,1]=4 := by
  decide +kernel

#print axioms double
#print axioms gap
end OrderedDepth
end Envelope

import UnaryGuess
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace Unary
variable {vs : List Nat} {f g : Energy} {k : Int}

variable {M : Nat}

def offsets (M : Nat) := (List.range (3*M+1)).map fun n : Nat => (n : Int)-M

theorem interval : k∈offsets M ↔ -(M : Int)≤k ∧ k≤2*(M : Int) := by
  simp only [offsets,List.mem_map,List.mem_range]
  constructor
  · rintro ⟨n,h,rfl⟩
    omega
  intro h
  exact ⟨(k+M).toNat,by omega,by omega⟩

def works (vs : List Nat) (f : Energy) (k : Int) :=
  [false,true].any fun b => (guesses vs).any (test vs f k b)

theorem worksLaw (s : Supported vs f) : works vs f k=true ↔ One f k := by
  simp only [works,List.any_eq_true]
  constructor
  · rintro ⟨_,_,_,_,h⟩
    exact valid s h
  intro p
  obtain ⟨b,z,m,h⟩ := witnesses (forward s p)
  exact ⟨b,by cases b <;> simp,z,m,h⟩

def solve (vs : List Nat) (f : Energy) (M : Nat) :=
  (offsets M).filter (works vs f)

theorem solveLaw (s : Supported vs f) (m : Bounded f M) :
    (solve vs f M).isEmpty=false ↔ ∃ k, One f k := by
  rw [boundedOffset s m]
  have t (ks : List Int) : ks.isEmpty=false ↔ ∃ k, k∈ks := by
    cases ks <;> simp
  rw [t]
  simp only [solve,List.mem_filter,interval,worksLaw s,and_assoc]

def bound (vs : List Nat) (f : Energy) :=
  (guesses vs).foldr (fun x m => max (f x).natAbs m) 0

theorem finite (s : Supported vs f) : Bounded f (bound vs f) := by
  intro x
  obtain ⟨y,m,d⟩ := guess vs x
  have v (ys : List Bits) (p : y∈ys) :
      (f y).natAbs≤ys.foldr (fun z n => max (f z).natAbs n) 0 := by
    induction ys with
    | nil => contradiction
    | cons a l ih =>
      rw [List.foldr_cons]
      rcases List.mem_cons.mp p with rfl|h
      · omega
      have := ih h
      omega
  have a := v _ m
  rw [s y x d] at a
  unfold bound
  omega

def decideOne (vs : List Nat) (f : Energy) :=
  !(solve vs f (bound vs f)).isEmpty

theorem complete (s : Supported vs f) : decideOne vs f=true ↔ ∃ k, One f k := by
  rw [decideOne,Bool.not_eq_true',solveLaw s (finite s)]

#print axioms complete
end Unary
end Residual
end Alignment
end CutModel

import SmallSix
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

namespace PairwiseCost
open Unary Alternating
variable {vs : List Nat} {f : Energy} {i j : Nat} {x y : Bits} {ss : List Site}

variable {D : SetList} {v s : Bits}

namespace Adaptive
namespace SmallConflict
open Sharp SupportGap Triples.Rewards LeafCount Guarded
variable {us : List Nat} {p q : Plan} {n k d : Nat} {g : Energy}

def consistent (a b c : Int) : Bool :=
  (a==0 || b==0 || c==0) || !((decide (0<a)) ^^ (decide (0<b)) ^^ (decide (0<c)))

def probe (f : Energy) (i j k : Nat) :=
  mixed f i j base == mixed f i j (setAt base k true) &&
  consistent (mixed f i j base) (mixed f j k base) (mixed f k i base)

theorem necessaryProbe (s : Supported vs f) (h : Ready f) (a : i∈vs) (b : j∈vs) (c : k∈vs) :
    probe f i j k=true := by
  obtain ⟨r,u⟩ := (balance _).mpr (obstruction s h.2)
  have e (l m : Nat) (x : l∈vs) (y : m∈vs) :
      mixed f l m base≠0 → (r l ^^ r m)=decide (0<mixed f l m base) :=
    fun z => u l m _ ⟨x,y,_,z,rfl⟩
  rw [probe,invariantMixed h.1 i j (setAt base k true),beq_self_eq_true,Bool.true_and]
  by_cases p : mixed f i j base=0
  · simp [consistent,p]
  by_cases q : mixed f j k base=0
  · simp [consistent,q]
  by_cases t : mixed f k i base=0
  · simp [consistent,t]
  simp only [consistent,← e i j a b p,← e j k b c q,← e k i c a t]
  cases r i <;> cases r j <;> cases r k <;> simp

#print axioms necessaryProbe
end SmallConflict
end Adaptive
end PairwiseCost
end Residual
end Alignment
end CutModel

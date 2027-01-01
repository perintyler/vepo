import KernelRequest
namespace Envelope
namespace Kernel
open Copies Binary Length
variable {w : Word} {i j x y z c d m n k : Nat}

variable {A : Matrix}

theorem witness (a : Orthogonal A n) (l : 2 ≤ n) :
    Over (· < n+n) (request A n) ∧ (request A n).length = volume n ∧
      Mixed (request A n) ∧ Null (block A n) (height n) (request A n) := by
  have o : Over (· < n+n) (request A n) := (letters (copiesAt A n) (n+n)).1
  obtain ⟨f,g,p⟩ := prescribed a l
  have e := lengthEq a (by omega) o f
  rw [p,Nat.mul_one] at e
  exact ⟨o,e,g,(shape a o).mpr f⟩

def history (A : Matrix) (n : Nat) (b : Bool) :=
  row (block A n) (n+n) (height n) b

theorem sharp (a : Orthogonal A n) (l : 2 ≤ n) :
    SameTo (· < n+n) (history A n true) (history A n false) k ↔ k < volume n := by
  rw [history,history,fullLaw (ternary a)]
  constructor
  · intro t
    obtain ⟨o,e,p⟩ := witness a l
    exact Nat.lt_of_not_ge (fun h => t ⟨_,o,by omega,p⟩)
  rintro h ⟨w,o,b,g,y⟩
  have := lower a (by omega) o g y
  omega

theorem raw (a : Orthogonal A n) (l : 2 ≤ n) :
    Picks (history A n true) (request A n) (n+n) ∧
    ¬ Picks (history A n false) (request A n) (n+n) := by
  obtain ⟨o,_,g,z⟩ := witness a l
  refine ⟨(kernel (ternary a) o).mpr ⟨g,z⟩,?_⟩
  rw [history,cut]
  rintro ⟨len,_,p⟩
  exact ((kept (by intro e;rw [e] at len;contradiction)).mp p.1).1 rfl

theorem arity (l : 2 ≤ n) :
    (volume n : Int) = (n^n : Nat) + sigma n (powers n) ∧
    n^n ≤ volume n ∧ volume n < 2*n^n := by
  have y : (n : Int)*powers n (n-1) = ((n^n : Nat) : Int) := by
    rw [Int.mul_comm,powers,← Int.pow_succ,show (n-1).succ=n by omega,Int.natCast_pow]
  have z := volumeEq n
  rw [y] at z
  have := sumPositive n n
  have h := dominates l n
  rw [powers,← Int.natCast_pow] at h
  omega

theorem size (l : 2 ≤ n) (A : Matrix) (b : Bool) :
    Bound (· < n+n) (history A n b) (5*(n+n)-1) := by
  rw [show 5*(n+n)-1=roof (n+n) (height n) by unfold roof height;omega]
  exact bounded ..

theorem family (k : Nat) (h : 1 ≤ k) :
    let n := 2^k
    let A := had k
    let I := (· < n+n)
    Bound I (history A n true) (5*(n+n)-1) ∧
    Bound I (history A n false) (5*(n+n)-1) ∧
    (∀ m, SameTo I (history A n true) (history A n false) m ↔ m < volume n) ∧
    2^(k*n) ≤ volume n ∧ volume n < 2*2^(k*n) := by
  have l : 2 ≤ 2^k := by
    simpa using Nat.pow_le_pow_right (by decide : 0<2) h
  have z := (arity l).2
  rw [← Nat.pow_mul] at z
  exact ⟨size l _ _,size l _ _,fun _ => sharp (hadLaw k) l,z⟩

#print axioms raw
#print axioms arity
#print axioms family

end Kernel
end Envelope

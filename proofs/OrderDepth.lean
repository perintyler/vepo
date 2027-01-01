import OrderDivide
namespace Envelope
namespace OrderedDepth
open RankedFork AuditWalk
variable {ids w xs ys zs bs : Word} {a b i j x y c n m B d k e T : Nat} {q : Test} {v : Bool}

def ceilBits (x : Nat) := if x≤1 then 0 else (x-1).log2+1
def counts (ids xs : Word) := sizes ids xs (keys ids)
def depth (ids xs : Word) := ceilBits (finish 0 (counts ids xs))
def trials (ids xs : Word) (e : Nat) :=
  let d := depth ids xs
  if d=0 then 0 else d+e

theorem ceiling : ceilBits x≤k ↔ x≤2^k := by
  unfold ceilBits
  have := Nat.two_pow_pos k
  split
  · omega
  have a := Nat.log2_lt (show x-1≠0 by omega) (k:=k)
  omega

theorem same (d : xs.Nodup) : depth ids xs≤k ↔ can ids k xs=true := by
  rw [depth,ceiling,←arithmetic,←normalLaw d]
  exact ⟨sufficient layout,necessity layout⟩

theorem zero (d : xs.Nodup) : depth ids xs=0 ↔ xs.length≤1 := by
  simpa [can] using same (ids:=ids) (k:=0) d

theorem bound (d : xs.Nodup) : finish 0 (counts ids xs)≤2^(xs.length-1) := by
  apply ceiling.mp
  exact (same d).mpr (scan d (by omega))

theorem cost (d : xs.Nodup) : trials ids xs e≤k ↔ can ids (k-e) xs=true := by
  rw [←same d]
  simp only [trials]
  split <;> omega

theorem optimal (h : Below (visible ids) B) (m : Many (visible ids))
    (g : Listed (visible ids) B xs) (d : xs.Nodup) (T : Nat) :
    Solved (visible ids) B xs e k T ↔ trials ids xs e≤k :=
  (decideBudget h m g d T).trans (cost d).symm

theorem forced (h : Below (visible ids) B) (g : Listed (visible ids) B xs)
    (d : xs.Nodup) (p : Policies (visible ids) B)
    (a : ForkTests.Possible xs (bit p) e k) : trials ids xs e≤k :=
  (cost d).mpr (necessary h g d p a)

theorem obstruction : counts [1,4] [0,2,3,5]=[1,2,1] ∧
    counts [2,4] [0,1,3,5]=[2,1,1] ∧ trials [1,4] [0,2,3,5] 0=3 ∧
    trials [2,4] [0,1,3,5] 0=2 := by
  decide +kernel

#print axioms same
#print axioms optimal
#print axioms forced
#print axioms obstruction
end OrderedDepth
end Envelope

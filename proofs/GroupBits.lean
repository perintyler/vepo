import GroupVerdict
namespace Envelope
namespace HistoryGroupPanel
open HistoryStarPanel Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n m x y : Nat}

def pack (v : Fin m → Bool) := (BitVec.ofBoolListLE (List.ofFn v)).toNat

theorem fitsBits (v : Fin m → Bool) : pack v < 2^m := by
  simpa only [pack,List.length_ofFn] using (BitVec.ofBoolListLE (List.ofFn v)).isLt

theorem recover (v : Fin m → Bool) (i : Fin m) : (pack v).testBit i.val = v i := by
  change (BitVec.ofBoolListLE (List.ofFn v)).getLsbD i.val=_
  have p : i.val < (List.ofFn v).length := by simp
  rw [BitVec.getLsbD_ofBoolListLE,List.getD_eq_getElem?_getD,List.getElem?_eq_getElem p]
  simp

theorem packed {v w : Fin m → Bool} : pack v=pack w ↔ v=w := by
  refine ⟨fun h => funext (fun i => ?_),fun h => h ▸ rfl⟩
  rw [← recover v i,← recover w i,h]

theorem within (hx : x<2^m) (hy : y<2^m) :
    (∀ i : Fin m, x.testBit i.val=y.testBit i.val) ↔ x=y := by
  refine ⟨fun h => Nat.eq_of_testBit_eq fun i => ?_,fun e _ => by rw [e]⟩
  by_cases hi : i<m
  · exact h ⟨i,hi⟩
  have a := Nat.testBit_mod_two_pow x m i
  have b := Nat.testBit_mod_two_pow y m i
  simp [Nat.mod_eq_of_lt hx,Nat.mod_eq_of_lt hy,hi] at a b
  exact a.trans b.symm

#print axioms fitsBits
#print axioms recover
#print axioms packed
#print axioms within
end HistoryGroupPanel
end Envelope

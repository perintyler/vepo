import CutLookup
namespace CutModel
namespace Cached

def disjoint : Nat → List Equation
  | 0 => []
  | n+1 => ⟨2*n,2*n+1,true⟩::disjoint n

theorem length (n : Nat) : (disjoint n).length=n := by
  induction n <;> simp_all [disjoint]

theorem untouched (n i : Nat) (a : 2*n≤i) :
    (direct (disjoint n)).id i=i := by
  induction n generalizing i with
  | zero => rfl
  | succ n ih =>
    simp only [disjoint,direct,fuse]
    rw [ih i (by omega),ih (2*n+1) (by omega),ite_eq_right (by omega)]

theorem allUsed (n : Nat) :
    ∃ bs, build (disjoint n)=some bs ∧ state bs=direct (disjoint n) ∧ bs.length=n := by
  induction n with
  | zero => exact ⟨[],rfl,rfl,rfl⟩
  | succ n ih =>
    obtain ⟨bs,a,b,l⟩ := ih
    have e : (lookup bs (2*n)).1≠(lookup bs (2*n+1)).1 := by
      change (state bs).id _≠(state bs).id _
      rw [b,untouched n _ (by omega),untouched n _ (by omega)]
      omega
    rw [disjoint,build,a,Option.bind_some]
    simp only [join,e,ite_false]
    refine ⟨_,rfl,?_,by simp [l]⟩
    rw [direct,← b,boundState]
    rfl

theorem separation (n i : Nat) :
    ∃ bs, build (disjoint n)=some bs ∧
      (literal (disjoint n) i).1=(measured bs i).1.1 ∧
      (literal (disjoint n) i).2=3^n ∧ (measured bs i).2=n+1 := by
  obtain ⟨bs,a,b,c⟩ := allUsed n
  refine ⟨bs,a,?_⟩
  rw [literalLaw,measuredLaw,c,length,← b]
  exact ⟨rfl,rfl,rfl⟩

#print axioms separation
end Cached
end CutModel

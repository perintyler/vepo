import RankedJoin
namespace Envelope
namespace RankedFork
open AuditWalk Leaves
variable {I : Nat → Prop} {ids w xs : Word} {a b i j x y c n m B d k e T : Nat} {E : Extension}

open Transcript
variable {ys zs : Word}

theorem bisect (h : Below I B) (m : Many I) (g : Listed I B xs)
    (a : Interleaved I xs) (b : xs.length≤2^(k-e)) (T : Nat) :
    Solved I B xs e k T := by
  induction k generalizing xs e T with
  | zero => exact trivialPlan (by simpa using b)
  | succ k ih =>
    by_cases d : xs.length≤1
    · exact trivialPlan d
    have u : e≤k := by
      apply Nat.le_of_not_gt
      intro v
      rw [show k+1-e=0 by omega,Nat.pow_zero] at b
      contradiction
    have w : xs.length≤2*2^(k-e) := by
      rw [show k+1-e=k-e+1 by omega,Nat.pow_succ,Nat.mul_comm] at b
      exact b
    obtain ⟨ys,zs,t,rfl,y,z,c,r,v,l,f⟩ := halve a (by omega) w
    obtain ⟨q,j,p⟩ := cut h m v T
    have gy : Listed I B ys := fun i s => g i (List.mem_append.mpr (.inl s))
    have gz : Listed I B zs := fun i s => g i (List.mem_append.mpr (.inr s))
    refine join q j ?_ ?_ (ih gy y c) (ih gz z r) ?_
    · intro i s b
      exact Bool.eq_false_iff.mpr (fun e => Nat.not_le_of_gt (l i s) ((p i (gy i s) b).mp e))
    · exact fun i s b => (p i (gz i s) b).mpr (f _ s)
    intro epos
    apply ih g a
    rwa [show k-(e-1)=k+1-e by omega]

theorem adaptiveExact (h : Below I B) (m : Many I) (g : Listed I B xs)
    (a : Interleaved I xs) (T : Nat) :
    Solved I B xs e k T ↔ xs.length≤2^(k-e) := by
  refine ⟨?_,fun b => bisect h m g a b T⟩
  rintro ⟨t,_,p⟩
  let r : Policies I B := fun _ => Ballot.lead _ _
  exact information (e:=e) (k:=k) (f:=bit r) (distinct a) ⟨t,p r⟩

#print axioms adaptiveExact
end RankedFork
end Envelope

import PooledRun
namespace Envelope
namespace ForkPool
open RankedFork AuditWalk Leaves ForkClass KeepTrial
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

open ForkLoss ForkHorizon ForkLimited

open EmitGraph

theorem subtotal {f : Nat → Nat} (a : ∀ x ∈ w, f x=k) :
    (w.map f).sum=w.length*k := by
  induction w with
  | nil => simp
  | cons x w ih =>
    rw [List.map_cons,List.sum_cons,a _ List.mem_cons_self,ih
      (fun _ m => a _ (List.mem_cons_of_mem _ m)),List.length_cons,Nat.succ_mul,Nat.add_comm]

theorem edgeCount (d : ids.Nodup) (l : Below (visible ids) T) :
    (edges (emit ids (tags ids T k) T i)).length=
      ids.length*(ids.length-1)+(k-ids.length)*ids.length := by
  let f := fun x => (ids.filter fun y => y≠x).length
  have a : (ids.map f).sum=ids.length*(ids.length-1) := by
    apply subtotal
    intro x p
    rw [← List.length_erase_of_mem p,d.erase_eq_filter]
    have e : (fun y : Nat => decide (y≠x))=(fun y => y != x) := by
      funext y
      apply Bool.eq_iff_iff.mpr
      simp
    unfold f
    rw [e]
  have b : ((List.range' T (k-ids.length)).map f).sum=(k-ids.length)*ids.length := by
    apply ForkGate.subtotal
    intro x p
    have h := (List.mem_range'_1.mp p).1
    unfold f
    rw [List.filter_eq_self.mpr]
    intro y u
    have := l y u
    simp;omega
  simp only [edges,emit,List.length_flatMap,List.map_map,Function.comp_def,List.length_map,
    inputs,fan,Nat.add_sub_cancel_left]
  change ((tags ids T k).map f).sum=_
  rw [tags,List.map_append,List.sum_append,a,b]

theorem costs (d : ids.Nodup) (l : Below (visible ids) T) :
    (edges (first ids T i)).length=2*ids.length+2 ∧
    (edges (second ids T i k)).length=
      ids.length*(ids.length-1)+(k-ids.length)*ids.length := by
  refine ⟨ForkGate.edgeCount,edgeCount d ?_⟩
  intro x p
  have := l x p
  unfold next
  omega

#print axioms costs
#print axioms check
#print axioms optimal
end ForkPool
end Envelope

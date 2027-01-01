import GatePacket
namespace Envelope
namespace ForkGate
open RankedFork AuditWalk Leaves ForkClass
variable {ids w u v : Word} {es : Edges} {I : Nat → Prop} {H : Row} {x y z a b c d i j k m n δ T : Nat}

open EmitGraph KeepTrial
variable {h B U : Nat} {r : Bool} {ws : List Word}

theorem subtotal {f : Nat → Nat} (a : ∀ x ∈ List.range' T n, f x=k) :
    ((List.range' T n).map f).sum=n*k := by
  induction n generalizing T with
  | zero => simp
  | succ n ih =>
    rw [List.range'_succ] at *
    rw [List.map_cons,List.sum_cons,a _ List.mem_cons_self,ih
      (fun _ m => a _ (List.mem_cons_of_mem _ m)),Nat.succ_mul,Nat.add_comm]

theorem edgeCount : (edges (emit T δ i w)).length=2*w.length+2+δ := by
  let f := fun x => ((build T δ w).parents x).length
  have a : f T=0 := by simp [f,build]
  have u : ((List.range' (T+1) (2+δ)).map f).sum=(2+δ)*1 := by
    apply subtotal
    intro x m
    obtain ⟨l,b⟩ := List.mem_range'_1.mp m
    simp [f,build,show x≠T by omega,show x<base T δ by unfold base;omega]
  have v : ((List.range' (T+1+(2+δ)) w.length).map f).sum=w.length*2 := by
    apply subtotal
    intro x m
    obtain ⟨l,b⟩ := List.mem_range'_1.mp m
    simp [f,build,show x≠T by omega,show ¬x<base T δ by unfold base;omega]
  simp only [edges,emit,List.length_flatMap,List.map_map,Function.comp_def,List.length_map]
  change ((List.range' T (w.length+3+δ)).map f).sum=_
  rw [show w.length+3+δ=2+δ+w.length+1 by omega,List.range'_succ,
    ←List.range'_append_1,List.map_cons,List.map_append,List.sum_cons,List.sum_append,a,u,v]
  omega

def cost (r : Bool) (n : Nat) := if r then (2*n+4,4*n+3) else (n+3,2*n+2)

theorem footprint :
    (make r T i w).rows.length=(cost r w.length).1 ∧
    (edges (make r T i w)).length=(cost r w.length).2 ∧
    Between T (T+(cost r w.length).1) (edges (make r T i w)) := by
  have rws := fun δ w => (rows (T:=T) (i:=i) (δ:=δ) (w:=w)).2
  cases r
  · obtain ⟨a,b⟩ := rws 0 w
    rw [a] at b
    exact ⟨a,edgeCount,b⟩
  obtain ⟨a,b⟩ := rws 1 (w++w)
  have e : (emit T 1 i (w++w)).rows.length=2*w.length+4 := by
    rw [a,List.length_append];omega
  rw [e] at b
  exact ⟨e,by simp [make,cost,edgeCount];omega,b⟩

#print axioms edgeCount
#print axioms footprint
end ForkGate
end Envelope

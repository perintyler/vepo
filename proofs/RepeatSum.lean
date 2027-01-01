import RepeatCut
namespace Envelope
namespace ForkRepeat
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label
variable {r : Nat}

theorem scaled (p : Sum H u c n) : Sum H (stack u r) c ((r+1)*n) := by
  induction r with
  | zero => simpa [stack] using p
  | succ r ih =>
    rw [stack,Nat.succ_mul (r+1)]
    exact Residual.sumAppend.mpr ⟨_,_,ih,p,rfl⟩

theorem charge (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (d : ids.Nodup) (v : y∈ids) (p : Sum (J ids w T H) (stack (middle ids T) r) y n) :
    (stack (middle ids T) r).length*2≤n+(r+1) := by
  induction r generalizing n with
  | zero => simpa [stack,middle] using midBound g e d v p
  | succ r ih =>
    obtain ⟨a,b,q,t,rfl⟩ := Residual.sumAppend.mp p
    have := ih q
    have := midBound g e d v t
    rw [stack,List.length_append]
    simp only [middle,List.length_map] at *
    omega

theorem discount (e : UnitRows (visible ids) H) (d : ids.Nodup) (v : y∈ids) :
    ∃ n, Sum (J ids w T H) (stack (middle ids T) r) y n ∧
    n+(r+1)=(stack (middle ids T) r).length*2 := by
  obtain ⟨m,p,f⟩ := fallback (w:=w) (T:=T) e d v
  have h : m.succ=ids.length*2 := by omega
  refine ⟨_,scaled p,?_⟩
  rw [stackLength,←Nat.mul_succ,h,middle,List.length_map,Nat.mul_assoc]

theorem subset (a : ids⊆w) : trial ids T r⊆ForkLadder.raw ids w T := by
  intro x u
  rcases List.mem_append.mp (trialMem.mp u) with v|v
  · exact List.mem_append_left _ v
  obtain ⟨z,t,rfl⟩ := List.mem_map.mp v
  exact List.mem_append_right _ (List.mem_map.mpr ⟨_,a t,rfl⟩)

#print axioms charge
#print axioms discount
end ForkRepeat
end Envelope

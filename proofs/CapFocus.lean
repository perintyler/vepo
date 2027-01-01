import AtomicLock
import WordScale
namespace Envelope
namespace Capping
open Copies Cells
variable {H G A : Row} {I : Nat → Prop} {w u : Word} {n j d : Nat}

theorem focus (a : Pure I H G) (o : Over I w) (l : 2 ≤ w.length)
    (s : Common G w j) (z : u ⊆ w) :
    ∃ d, Common H w d ∧ cost H u d ≤ cost G u j ∧ ∀ x ∈ w, Used I H x d := by
  let k := cost G w j + 1
  let v := w ++ FixedProbe.many u k
  have e : Over I v := by
    intro x m
    exact (List.mem_append.mp m).elim (o x) (FixedProbe.over (fun i b => o i (z b)) k x)
  have b : 2 ≤ v.length := by simp [v];omega
  have t : Sum G v j (cost G w j + k * cost G u j) :=
    FixedProbe.add.mpr ⟨_,_,realize s,FixedProbe.repeatedSum (realize (fun i h => s i (z h))) k,rfl⟩
  obtain ⟨d,m,r⟩ := attain t
  have f := (a v e b d m).mpr r
  obtain ⟨p,q,y,g,h⟩ := FixedProbe.add.mp f.1
  obtain ⟨i,iSum,sm⟩ := FixedProbe.unscale (k:=k) (by unfold k;omega) g
  refine ⟨d,common y,?_,fun x u => ⟨v,e,List.mem_append_left _ u,b,m,f⟩⟩
  have le := r.2 _ _ t
  unfold Before at le
  have cut : i ≤ cost G u j := by
    apply Nat.le_of_not_gt
    intro lt
    have lb := Nat.mul_le_mul_left k lt
    rw [Nat.mul_succ] at lb
    have lk : cost G w j < k := Nat.lt_succ_self _
    omega
  exact Nat.le_trans (lower iSum) cut

#print axioms focus
end Capping
end Envelope

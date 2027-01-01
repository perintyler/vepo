import CellTests
namespace Envelope
namespace Cells
open Copies Winners
variable {H G A : Row} {I : Nat → Prop} {x j n B : Nat} {w : Word}
variable {E : Extension} {i : Nat}

def raise (H : Row) (j : Nat) : Row := fun x i n =>
  ∃ m, H x i m ∧ n = m + if i=j then 1 else 0

theorem raiseBound (a : Bound I H B) : Bound I (raise H j) B := by
  refine ⟨a.visible,?_⟩
  rintro x i n ⟨m,e,_⟩
  exact a.row x i m e

theorem raiseDelay : Delay I H (raise H j) := by
  rintro x _ i n ⟨m,e,rfl⟩
  exact ⟨m,e,Nat.le_add_right ..⟩

theorem raiseReach : Leaves.ReachEq I H (raise H j) := by
  intro x i _ _
  exact ⟨fun ⟨m,e⟩ => ⟨_,m,e,rfl⟩,fun ⟨_,m,e,_⟩ => ⟨m,e⟩⟩

theorem breaks (a : Bound I H B) (u : Used I H x j) :
    ¬Substitutable I H (raise H j) := by
  intro s
  obtain ⟨m,e,h⟩ := ((history a (raiseBound a) raiseDelay).mp s).2 x j u
  have := (shortest (reached u)).2 m e
  simp at h
  omega

theorem pathDelay (E : Extension) :
    Delay (fun _ => True) (Path E H) (Path E (raise H j)) := by
  intro x _ i n t
  induction t with
  | old e =>
    obtain ⟨m,h,rfl⟩ := e
    exact ⟨m,.old h,Nat.le_add_right ..⟩
  | self e => exact ⟨_,.self e,Nat.le_refl _⟩
  | step e h _ ih =>
    obtain ⟨m,t,l⟩ := ih
    exact ⟨_,.step e h t,Nat.succ_le_succ l⟩

theorem otherPath (h : Path E H x i n) (t : i≠j) : Path E (raise H j) x i n := by
  induction h with
  | old e => exact .old ⟨_,e,by simp [t]⟩
  | self e => exact .self e
  | step e m _ ih => exact .step e m (ih t)

theorem otherSum (h : Sum (Path E H) w i n) (t : i≠j) :
    Sum (Path E (raise H j)) w i n := by
  induction w generalizing n with
  | nil => exact h
  | cons x w ih =>
    obtain ⟨a,b,r,s,e⟩ := h
    exact ⟨a,b,otherPath r t,ih s,e⟩

theorem unaffected (s : Picks (Path E H) w i) (t : i≠j) :
    Picks (Path E (raise H j)) w i := by
  obtain ⟨l,n,a,b⟩ := s
  refine ⟨l,n,otherSum a t,fun c m r => ?_⟩
  obtain ⟨d,k,g,y⟩ := forward (pathDelay E) (fun _ _ => trivial) _ _ r
  have := b d k g
  unfold Before at *
  omega

#print axioms breaks
#print axioms unaffected
end Cells
end Envelope

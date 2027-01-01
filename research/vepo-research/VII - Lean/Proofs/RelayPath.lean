import RelayLegal
namespace Envelope
namespace Routed
open Prune Leaves Attached
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

def fee (B c : Nat) := if c<B then 1 else 0

theorem lift (r : Room I E B K) (h : Bound I H B) (f : E.fresh x)
    (p : Path E H x c n) : Path (route E B K) H x c (n+fee B c) := by
  induction p with
  | old t => exact False.elim ((sep h r.late).1 _ (h.row _ _ _ t).1 f)
  | self t =>
    simp only [fee,ite_eq_right (Nat.not_lt_of_ge (r.late _ f)),Nat.add_zero]
    exact .self (.inl t)
  | @step i y c n _ m t ih =>
    have b := List.mem_map_of_mem (f:=stepID B K i) m
    rw [← ordinary r f] at b
    rw [show n+1+fee B c=n+fee B c+1 by omega]
    refine .step (.inl f) b ?_
    rcases sides r h f m with ⟨v,l⟩|⟨v,l⟩
    · have a := (fromOld (sep h r.late) v).mp t
      simp only [stepID,ite_eq_left l,fee,ite_eq_left (h.row _ _ _ a).2]
      exact .step (.inr ⟨i,⟨f,y,m,l⟩,rfl⟩) (relay.mpr ⟨m,l⟩) (.old a)
    simp only [stepID,ite_eq_right (Nat.not_lt_of_ge l)]
    exact ih v

theorem belowRelay (r : Room I E B K) (h : Bound I H B) (e : entry E B x)
    (p : Path (route E B K) H (K+x) c n) :
    (c=K+x ∧ n=0) ∨ (c<B ∧ Path E H x c n) := by
  have sh := sep h (lateRoute r)
  rcases (branch sh (.inr ⟨x,e,rfl⟩)).mp p with v|⟨y,m,k,t,rfl⟩
  · exact .inl v
  obtain ⟨u,l⟩ := relay.mp m
  have a := ((sides r h e.1 u).resolve_right (by intro b;omega)).1
  have b := (fromOld sh a).mp t
  exact .inr ⟨(h.row _ _ _ b).2,.step e.1 u (.old b)⟩

theorem strip (r : Room I E B K) (h : Bound I H B) (f : E.fresh x)
    (p : Path (route E B K) H x c n) :
    (∃ k, Path E H x c k ∧ n=k+fee B c) ∨
      ∃ z k, entry E B z ∧ c=K+z ∧ Path E H x z k ∧ n=k+1 := by
  induction p with
  | old t => exact False.elim ((sep h r.late).1 _ (h.row _ _ _ t).1 f)
  | self t => exact .inl ⟨0,.self f,by simp [fee,Nat.not_lt_of_ge (r.late _ f)]⟩
  | @step i y c n _ m t ih =>
    rw [ordinary r f] at m
    obtain ⟨z,b,rfl⟩ := List.mem_map.mp m
    rcases sides r h f b with ⟨v,l⟩|⟨v,l⟩
    · simp only [stepID,ite_eq_left l] at t
      have e : entry E B i := ⟨f,z,b,l⟩
      rcases belowRelay r h e t with ⟨a,d⟩|⟨a,d⟩
      · exact .inr ⟨i,0,e,a,.self f,by omega⟩
      exact .inl ⟨n,d,by simp [fee,a]⟩
    simp only [stepID,ite_eq_right (Nat.not_lt_of_ge l)] at ih
    rcases ih v with ⟨k,d,u⟩|⟨j,k,e,a,d,u⟩
    · exact .inl ⟨_,.step f b d,by omega⟩
    exact .inr ⟨j,_,e,a,.step f b d,by omega⟩

#print axioms lift
#print axioms strip
end Routed
end Envelope

import MenuRealize
namespace Envelope
namespace LiteralTest
namespace Menus
open Duel Leaves Prune
variable {I : Nat → Prop} {E F : Extension} {H G : Row} {x c n d m B K : Nat} {w : Word}

theorem oldBound (h : Bound I H B) (s : Separate I H E)
    (z : ∃ i∈w, I i) (a : Sum (Literal I E H) w c n) : c<B := by
  induction w generalizing n with
  | nil => simp at z
  | cons x xs ih =>
    obtain ⟨u,v,p,q,_⟩ := a
    obtain ⟨i,m,b⟩ := z
    rcases List.mem_cons.mp m with rfl|t
    · exact (h.row _ _ _ ((original s b).mp p)).2
    exact ih ⟨i,t,b⟩ q

theorem menuBound (h : Bound I H B) {ts} (z : mixed ts) (a : total I H ts c n) :
    c<B := by
  induction ts generalizing n with
  | nil => simp [mixed] at z
  | cons t ts ih =>
    obtain ⟨u,v,p,q,_⟩ := a
    obtain ⟨i,m⟩ := z
    rcases List.mem_cons.mp m with rfl|j
    · exact (h.row _ _ _ p).2
    exact ih ⟨i,j⟩ q

theorem necessary (h : Bound I H B) (g : Bound I G B) (a : Raw I H G) : agree I H G := by
  intro ts v m c
  obtain ⟨E,K,w,r,o,l,b,f⟩ := realize I B ts v
  have z : ∃ i∈w, I i := by
    obtain ⟨i,u⟩ := m
    exact ⟨i,b i u⟩
  have e (A : Row) (k : Bound I A B) (i n : Nat) :
      Sum (Literal I E A) w i n ↔ total I A ts i n :=
    ⟨fun p => (f A k i n (oldBound k (sep k r.late) z p)).mp p,
      fun p => (f A k i n (menuBound k m p)).mpr p⟩
  simpa only [Picks,Best,win,l,e _ h,e _ g] using a E r.legal
    (sep h r.late) (sep g r.late) w o z c

theorem law (h : Bound I H B) (g : Bound I G B) :
    Equivalent I H G ↔ Off I H G ∧ Pure I (closed I H) (closed I G) ∧ agree I H G := by
  rw [parts h g,show Raw I H G ↔ agree I H G from ⟨necessary h g,sufficient⟩]

#print axioms law
end Menus
end LiteralTest
end Envelope

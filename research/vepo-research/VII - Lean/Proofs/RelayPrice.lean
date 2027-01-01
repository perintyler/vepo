import RelaySum
namespace Envelope
namespace Routed
open Prune Leaves Attached
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

abbrev batch (B s : Nat) (w : Word) := test (B+s) s w

theorem inputs (o : Over I w) : Over (wired I B s a).fresh (batch B s w) :=
  fun x m => .inr ((sources (a:=a) o) x m).1

theorem upOld (r : Room I (wired I B s a) B K) (h : Bound I H B)
    (ia : I a) (o : Over I w) (ne : w≠[]) (b : c<B)
    (p : Sum H (a::w) c n) :
    Sum (Path (route (wired I B s a) B K) H) (batch B s w) c
      (w.length+1+n+(w.length+1)) := by
  have t : Sum (Path (original I B s a) H) (batch B s w) c (w.length+1+n) :=
    (probeSum (raiseBound h (Nat.le_add_right B s)) ia o ne).mpr
      (.inr ⟨by omega,n,p,rfl⟩)
  simpa [charge,b,batch,test] using sumUp r h (inputs o) (retain t)

theorem compete (r : Room I (wired I B s a) B K) (h : Bound I H B)
    (ia : I a) (o : Over I w) (ne : w≠[]) :
    Sum (Path (route (wired I B s a) B K) H) (batch B s w) (B+s)
      (w.length+1+s) := by
  have t : Sum (Path (original I B s a) H) (batch B s w) (B+s) (w.length+1+s) :=
    (probeSum (raiseBound h (Nat.le_add_right B s)) ia o ne).mpr (.inl ⟨rfl,rfl⟩)
  simpa [charge,show ¬B+s<B by omega] using sumUp r h (inputs o) (retain t)

theorem lowerFresh (h : Bound I H B) (ia : I a) (o : Over I w) (ne : w≠[])
    (b : B≤c) (v : Sum (Path (wired I B s a) H) (batch B s w) c n) :
    w.length+1+s≤n := by
  by_cases e : c<B+s
  · obtain ⟨k,t,d⟩ := bypass h ia (sources o) b e v
    have := (probeSum (raiseBound h (Nat.le_add_right B s)) ia o ne).mp t
    omega
  have := (probeSum (raiseBound h (Nat.le_add_right B s)) ia o ne).mp
    (above h ia (sources o) (by omega) v)
  omega

theorem classify (r : Room I (wired I B s a) B K) (h : Bound I H B)
    (ia : I a) (o : Over I w) (ne : w≠[])
    (p : Sum (Path (route (wired I B s a) B K) H) (batch B s w) c n) :
    (B≤c ∧ w.length+1+s≤n) ∨ w.length+1+s<n ∨
    (c<B ∧ ∃ m, Sum H (a::w) c m ∧ n=w.length+1+m+(w.length+1)) := by
  have len : (batch B s w).length=w.length+1 := by simp [batch,test]
  by_cases l : c<K
  · obtain ⟨k,v,e⟩ := sumDown r h (inputs o) l p
    by_cases b : c<B
    · simp only [charge,ite_eq_left b,len] at e
      rcases (cheap h ia (sources o) b v).2 with u|u
      · rcases (probeSum (raiseBound h (Nat.le_add_right B s)) ia o ne).mp u with j|⟨_,m,d,t⟩
        · omega
        exact .inr (.inr ⟨b,m,d,by omega⟩)
      omega
    exact .inl ⟨by omega,Nat.le_trans (lowerFresh h ia o ne (by omega) v) (by omega)⟩
  obtain ⟨k,v,e,u⟩ := sumHigh r h (inputs o) (by omega) p
  have d := lowerFresh h ia o ne (u (by simp [batch,test])).1 v
  omega

#print axioms classify
end Routed
end Envelope

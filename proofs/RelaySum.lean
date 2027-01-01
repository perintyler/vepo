import RelayClean
namespace Envelope
namespace Routed
open Prune Leaves Attached
variable {I : Nat → Prop} {H G : Row} {B K s a x y z c n k m T : Nat} {w : Word} {E : Extension}

def charge (B c : Nat) (w : Word) := if c<B then w.length else 0

theorem sumUp (r : Room I E B K) (h : Bound I H B) (o : Over E.fresh w)
    (p : Sum (Path E H) w c n) :
    Sum (Path (route E B K) H) w c (n+charge B c w) := by
  induction w generalizing n with
  | nil => simpa [Sum,charge] using p
  | cons x xs ih =>
    obtain ⟨u,v,t,y,rfl⟩ := p
    refine ⟨_,_,lift r h (o x List.mem_cons_self) t,
      ih (fun i m => o i (List.mem_cons_of_mem _ m)) y,?_⟩
    unfold charge fee;rw [List.length_cons];split <;> omega

theorem sumDown (r : Room I E B K) (h : Bound I H B) (o : Over E.fresh w) (l : c<K)
    (p : Sum (Path (route E B K) H) w c n) :
    ∃ k, Sum (Path E H) w c k ∧ n=k+charge B c w := by
  induction w generalizing n with
  | nil => exact ⟨n,p,by simp [charge]⟩
  | cons x xs ih =>
    obtain ⟨u,v,t,y,rfl⟩ := p
    obtain ⟨k,a,b⟩ := ih (fun i m => o i (List.mem_cons_of_mem _ m)) y
    rcases strip r h (o x List.mem_cons_self) t with ⟨j,d,e⟩|⟨z,_,_,e,_⟩
    · refine ⟨j+k,⟨j,k,d,a,rfl⟩,?_⟩
      subst u v
      unfold charge fee;rw [List.length_cons];split <;> omega
    omega

theorem sumHigh (r : Room I E B K) (h : Bound I H B) (o : Over E.fresh w) (l : K≤c)
    (p : Sum (Path (route E B K) H) w c n) :
    ∃ k, Sum (Path E H) w (c-K) k ∧ n=k+w.length ∧ (w≠[] → B≤c-K ∧ c-K<K) := by
  induction w generalizing n with
  | nil => exact ⟨n,p,by simp⟩
  | cons x xs ih =>
    obtain ⟨u,v,t,y,rfl⟩ := p
    obtain ⟨k,a,b,_⟩ := ih (fun i m => o i (List.mem_cons_of_mem _ m)) y
    rcases strip r h (o x List.mem_cons_self) t with ⟨j,d,e⟩|⟨z,j,f,e,d,g⟩
    · have := limit r h d;omega
    have b' := r.late _ f.1
    have l' := r.space _ f.1
    exact ⟨j+k,⟨j,k,by rwa [show c-K=z by omega],a,rfl⟩,by rw [List.length_cons];omega,
      fun _ => by omega⟩

theorem notRelay (r : Room I E B K) (h : Bound I H B) (o : Over E.fresh w)
    (p : Picks (Path (route E B K) H) w c) : c<K := by
  obtain ⟨len,n,s,v⟩ := p
  by_cases b : c<K
  · exact b
  obtain ⟨k,t,e,u⟩ := sumHigh r h o (by omega) s
  have l := (u (by intro a;simp [a] at len)).1
  have := v _ _ (sumUp r h o t)
  simp only [charge,ite_eq_right (Nat.not_lt_of_ge l),Before] at this
  omega

#print axioms notRelay
end Routed
end Envelope

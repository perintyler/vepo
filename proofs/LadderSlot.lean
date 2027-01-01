import LadderForce
namespace Envelope
namespace ForkLadder
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open Label
variable {r : Label}

variable {f : Nat → Nat}

theorem specialSum (d : u.Nodup) (a : y∈u) (p : H (f y) c m)
    (t : ∀ x∈u, x≠y → H (f x) c k) :
    ∃ n, Sum H (u.map f) c n ∧ n+k=u.length*k+m := by
  induction u with
  | nil => contradiction
  | cons x u ih =>
    obtain ⟨z,r⟩ := List.nodup_cons.mp d
    rw [List.length_cons,Nat.succ_mul]
    rcases List.mem_cons.mp a with rfl|a
    · have v : Sum H (u.map f) c ((u.map f).length*k) := by
        apply flat
        intro y h
        obtain ⟨b,e,rfl⟩ := List.mem_map.mp h
        exact t b (List.mem_cons_of_mem _ e) (fun j => z (j ▸ e))
      rw [List.length_map] at v
      exact ⟨m+u.length*k,⟨_,_,p,v,rfl⟩,by omega⟩
    obtain ⟨n,v,h⟩ := ih r a (fun b e => t b (List.mem_cons_of_mem _ e))
    exact ⟨k+n,⟨_,_,t _ List.mem_cons_self (fun g => z (g.symm ▸ a)),v,rfl⟩,by omega⟩

theorem specialMin (d : u.Nodup) (a : y∈u)
    (p : ∀ j, H (f y) c j → m≤j)
    (t : ∀ x∈u, x≠y → ∀ j, H (f x) c j → k≤j)
    (s : Sum H (u.map f) c n) : u.length*k+m≤n+k := by
  induction u generalizing n with
  | nil => contradiction
  | cons x u ih =>
    obtain ⟨z,r⟩ := List.nodup_cons.mp d
    obtain ⟨b,h,v,q,rfl⟩ := s
    rw [List.length_cons,Nat.succ_mul]
    rcases List.mem_cons.mp a with rfl|a
    · have l : (u.map f).length*k≤h := by
        apply (minimum q ?_).1
        intro y e
        obtain ⟨i,j,rfl⟩ := List.mem_map.mp e
        exact t _ (List.mem_cons_of_mem _ j) (fun g => z (g ▸ j))
      rw [List.length_map] at l
      have := p _ v
      omega
    have := ih r a (fun _ e => t _ (List.mem_cons_of_mem _ e)) q
    have := t _ List.mem_cons_self (fun g => z (g.symm ▸ a)) _ v
    omega

#print axioms specialSum
#print axioms specialMin
end ForkLadder
end Envelope

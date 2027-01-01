import ReturnClass
namespace Envelope
namespace ForkReturn
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit ForkSlots ForkWeight ForkSkew

abbrev loop (ids hs : Word) (B i y : Nat) := road ids hs B i i y

theorem starts (e : (a,b)∈line i (hs++[y])) : a∈i::hs := by
  induction hs generalizing i with
  | nil =>
    simp [line] at e
    simp [e]
  | cons c hs ih =>
    rcases List.mem_cons.mp e with p|p
    · simp at p; simp [p]
    exact List.mem_cons_of_mem _ (ih p)

variable (r : Route ids hs B i h T x y)
include r

theorem clean : (i::(hs++[y])).Nodup := by
  have f : i∉hs := fun p => (atRank.mp (r.available p)).2.1 rfl
  have g : y∉hs := fun p => (atRank.mp (r.available p)).2.2 r.right
  have j : i≠y := fun e => r.inv (e.symm ▸ r.right)
  simp [List.nodup_append,r.clean,j,f]
  grind

theorem time (u : a∈ids) (p : Walk (loop ids hs B i y) a c n) :
    a=c ∧ n=0 ∨ c∈i::(hs++[y]) ∧ (i::(hs++[y])).idxOf c+1≤n := by
  induction p with
  | start => exact .inl ⟨rfl,rfl⟩
  | @step b d k t e ih =>
    right
    rcases List.mem_append.mp e with e|e
    · have h := (RankedFork.edge.mp e).2.2
      simp [h]
    refine ⟨List.mem_cons_of_mem _ (endpoints e).2,?_⟩
    have f := advance (clean r) e
    rcases ih with ⟨g,_⟩|⟨_,s⟩
    · have w : b∈ids := g ▸ u
      rcases List.mem_cons.mp (starts e) with h|h
      · exact (r.inv (h ▸ w)).elim
      exact ((atRank.mp (r.available h)).2.2 w).elim
    omega

theorem arrival (u : a∈ids) (p : Walk (loop ids hs B i y) a y n) :
    a=y ∧ n=0 ∨ hs.length+2≤n := by
  rcases time r u p with e|⟨_,f⟩
  · exact .inl e
  have d : i≠y := fun e => r.inv (e.symm ▸ r.right)
  have g : y∉hs := fun p => (atRank.mp (r.available p)).2.2 r.right
  simp [List.idxOf_cons,List.idxOf_append,d,g] at f
  exact .inr (by omega)

#print axioms time
#print axioms arrival
end ForkReturn
end Envelope

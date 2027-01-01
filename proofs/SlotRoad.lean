import SlotLine
namespace Envelope
namespace ForkSlots
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}

variable (r : Route ids hs B i h T x y)
include r

theorem forbidden : i∉x::(hs++[y]) := by
  have u : i∉hs := fun v => (atRank.mp (r.available v)).2.1 rfl
  have a : i≠x := fun e => r.inv (e.symm ▸ r.left)
  have b : i≠y := fun e => r.inv (e.symm ▸ r.right)
  simp [a,b,u]

theorem noExit (e : (i,c)∈road ids hs B i x y) : False := by
  rcases List.mem_append.mp e with e|e
  · exact r.inv (RankedFork.edge.mp e).2.1
  exact forbidden r (endpoints e).1

theorem exactLength (v : c≠i) (p : Walk (road ids hs B i x y) a c n) :
    (x::(hs++[y])).idxOf a+n=(x::(hs++[y])).idxOf c := by
  induction p with
  | start => simp
  | @step b d k t e ih =>
    have f : b≠i := fun z => noExit r (z ▸ e)
    rcases List.mem_append.mp e with g|g
    · exact (v (RankedFork.edge.mp g).2.2).elim
    rw [← Nat.add_assoc,ih f,advance (simple r) g]

theorem origin (v : a∈ids) (b : c≠i) (p : Walk (road ids hs B i x y) a c n)
    (d : a≠c) : a=x ∧ c∈hs++[y] ∧ (c=y → n=hs.length+1) := by
  have l := exactLength r b p
  have k : 0<n := by cases p <;> simp_all
  have f : c∈hs++[y] := by
    cases p with
    | start => contradiction
    | step _ e =>
      rcases List.mem_append.mp e with e|e
      · exact (b (RankedFork.edge.mp e).2.2).elim
      exact (endpoints e).2
  have t : y∉hs := fun m => (atRank.mp (r.available m)).2.2 r.right
  have q : a=x := by
    have u : a∈x::(hs++[y]) := List.idxOf_lt_length_iff.mp
      (by have := List.idxOf_le_length (l:=x::(hs++[y])) (a:=c)
          omega)
    have j : a∉hs := fun m => (atRank.mp (r.available m)).2.2 v
    simp only [List.mem_cons,List.mem_append,List.not_mem_nil,or_false] at u
    rcases u with u|u|u
    · exact u
    · contradiction
    have lim := List.idxOf_lt_length_iff.mpr (List.mem_cons_of_mem x f)
    have last : (x::(hs++[y])).idxOf a=hs.length+1 := by
      rw [u];simp [List.idxOf_cons,List.idxOf_append,t,r.diff]
    simp only [List.length_cons,List.length_append,List.length_nil] at lim
    omega
  refine ⟨q,f,?_⟩
  intro e
  rw [q,e] at l
  simpa [List.idxOf_cons,List.idxOf_append,t,r.diff] using l

#print axioms exactLength
#print axioms origin
end ForkSlots
end Envelope

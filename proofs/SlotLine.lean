import SlotTrim
namespace Envelope
namespace ForkSlots
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}

def line (x : Nat) : Word → Edges
  | [] => []
  | a::u => (x,a)::line a u

theorem endpoints (e : (a,b)∈line x u) : a∈x::u ∧ b∈u := by
  induction u generalizing x with
  | nil => contradiction
  | cons c u ih =>
    rcases List.mem_cons.mp e with t|r
    · simp at t; simp [t]
    obtain ⟨p,q⟩ := ih r
    exact ⟨List.mem_cons_of_mem _ p,List.mem_cons_of_mem _ q⟩

theorem advance (d : (x::u).Nodup) (e : (a,b)∈line x u) :
    (x::u).idxOf a+1=(x::u).idxOf b := by
  induction u generalizing x with
  | nil => contradiction
  | cons c u ih =>
    obtain ⟨t,r⟩ := List.nodup_cons.mp d
    rcases List.mem_cons.mp e with k|k
    · simp at k
      have : x≠c := by intro j;exact t (by simp [j])
      simp [k,List.idxOf_cons,this]
    have z := ih r k
    have p := endpoints k
    have y : x≠a := fun q => t (q.symm ▸ p.1)
    have f : x≠b := fun q => t (List.mem_cons_of_mem _ (q.symm ▸ p.2))
    rw [List.idxOf_cons,List.idxOf_cons (y:=b)]
    simp [y,f,z]

theorem endPath (e : line x (u++[y])⊆es) : Walk es x y (u.length+1) := by
  induction u generalizing x with
  | nil => exact .step .start (e List.mem_cons_self)
  | cons a u ih =>
    have t : Walk es x a 1 := .step .start (e List.mem_cons_self)
    have v := ih (x:=a) (fun _ p => e (List.mem_cons_of_mem _ p))
    rw [List.length_cons,show u.length+1+1=1+(u.length+1) by omega]
    exact join t v

def road (ids hs : Word) (B i x y : Nat) := graph ids B i ++ line x (hs++[y])

structure Route (ids hs : Word) (B i h T x y : Nat) : Prop extends Setup ids x y i B where
  lowT : B≤T
  clean : hs.Nodup
  available : hs⊆free ids i T
  budget : hs.length<h

theorem simple (r : Route ids hs B i h T x y) : (x::(hs++[y])).Nodup := by
  have v : x∉hs := fun a => (atRank.mp (r.available a)).2.2 r.left
  have u : y∉hs := fun a => (atRank.mp (r.available a)).2.2 r.right
  simp [List.nodup_append,r.clean,r.diff,v]
  grind

#print axioms advance
#print axioms endPath
#print axioms simple
end ForkSlots
end Envelope

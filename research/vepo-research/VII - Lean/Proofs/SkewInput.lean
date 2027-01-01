import WeightExact
namespace Envelope
namespace ForkSkew
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight
variable {r : Nat}

def extra (ids : Word) (T i : Nat) := middle (ForkWeight.later ids i) T
def inputs (ids : Word) (T i r : Nat) := trial ids T r ++ extra ids T i

theorem extraMem : x∈ForkWeight.later ids i ↔ x∈ids ∧ i<x := by
  simp [ForkWeight.later]

theorem part : extra ids T i⊆trial ids T r := by
  intro x u
  obtain ⟨y,v,rfl⟩ := List.mem_map.mp u
  exact trialMem.mpr (List.mem_append_left _ (List.mem_map.mpr ⟨_,(extraMem.mp v).1,rfl⟩))

theorem mem : x∈inputs ids T i r ↔ x∈trial ids T r :=
  ⟨fun h => (List.mem_append.mp h).elim id (fun f => part f),List.mem_append_left _⟩

theorem unique (d : ids.Nodup) :
    (inputs ids T i r).eraseDups=ForkLadder.raw ids ids T := by
  rw [inputs,List.eraseDups_append]
  have t : (extra ids T i).removeAll (trial ids T r)=[] := by
    apply List.eq_nil_iff_forall_not_mem.mpr
    intro x
    simp [List.removeAll]
    exact fun h => part h
  simp [t,distinctTrial d]

theorem retainedList (g : Bound (visible ids) H T) (d : ids.Nodup) (a : ids⊆w) :
    maxima (J ids w T H) (inputs ids T i r)=ForkLadder.upper ids T := by
  classical
  rw [←ForkRepeat.retained (r:=r) g d a]
  unfold maxima
  rw [unique d,distinctTrial d]
  simp only [mem]

#print axioms unique
#print axioms retainedList
end ForkSkew
end Envelope

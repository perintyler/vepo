import ReturnPlan
namespace Envelope
namespace ForkPareto
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight ForkReturn
variable {r : Nat}

def tops (ids : Word) (T r : Nat) := ids++List.replicate r T
def inputs (ids : Word) (T r : Nat) := ForkLadder.raw ids (tops ids T r) T

theorem inTops : x∈tops ids T r ↔ x∈ids ∨ r≠0 ∧ x=T := by
  simp [tops,List.mem_replicate]

theorem topPart : ids⊆tops ids T r := fun _ u => inTops.mpr (.inl u)

theorem narrow (b : Below (visible ids) T) (d : ids.Nodup) :
    (tops ids T (min r 1)).Nodup := by
  rw [tops,List.nodup_append]
  refine ⟨d,List.nodup_replicate.mpr (by omega),?_⟩
  rintro x v _ p rfl
  exact Nat.ne_of_lt (b _ v) (List.mem_replicate.mp p).2

theorem extendOne :
    inputs ids T (r+1)=inputs ids T r++[ForkLadder.code T (tip T)] := by
  simp [inputs,ForkLadder.raw,ForkLadder.upper,tops,List.replicate_succ',List.append_assoc]

theorem sameSet : x∈inputs ids T r ↔ x∈inputs ids T (min r 1) := by
  have e : ∀ y, y∈tops ids T r ↔ y∈tops ids T (min r 1) := by
    intro y
    rw [inTops,inTops,show min r 1≠0 ↔ r≠0 by omega]
  simp only [inputs,ForkLadder.raw,ForkLadder.upper,List.mem_append,List.mem_map,e]

theorem erase (b : Below (visible ids) T) (d : ids.Nodup) :
    (inputs ids T r).eraseDups=inputs ids T (min r 1) := by
  induction r with
  | zero => exact noDup (distinct d (narrow (r:=0) b d))
  | succ r ih =>
    cases r with
    | zero => exact noDup (distinct d (narrow (r:=1) b d))
    | succ r =>
      have h : ForkLadder.code T (tip T)∈inputs ids T (r+1) :=
        List.mem_append_right _ (List.mem_map.mpr ⟨_,inTops.mpr (.inr ⟨by omega,rfl⟩),rfl⟩)
      rw [extendOne,List.eraseDups_append,ih]
      simp [List.removeAll,h]

#print axioms sameSet
#print axioms erase
end ForkPareto
end Envelope

import ParetoBest
namespace Envelope
namespace ForkPareto
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight ForkReturn
variable {r : Nat}

theorem root (a : tops ids T r⊆w) : Sum (J ids w T H) (inputs ids T r) T ((inputs ids T r).length*2) := by
  apply flat
  intro x f
  have u : J ids w T H T T 0 :=
    .self ((existsLabel (r:=anchor) (ids:=ids) (w:=w) (T:=T)).mpr (by simp [ForkLadder.labels]))
  rcases List.mem_append.mp (fits a f) with p|p
  · obtain ⟨x,v,rfl⟩ := List.mem_map.mp p
    exact ForkLadder.step (by simp [ForkLadder.labels,v]) (by simp [parents])
      (ForkLadder.step (r:=helper x) (by simp [ForkLadder.labels,v]) List.mem_cons_self u)
  obtain ⟨x,v,rfl⟩ := List.mem_map.mp p
  exact ForkLadder.step (by simp [ForkLadder.labels,v]) List.mem_cons_self
    (ForkLadder.step (by simp [ForkLadder.labels,v]) List.mem_cons_self u)


theorem crosses (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H) (d : ids.Nodup)
    (a : tops ids T r⊆w) (v : x∈ids) (p : y∈ids) (u : x≠y) (z : H x y n) :
    Sum (J ids w T H) (ForkLadder.upper (tops ids T r) T) y (n+ids.length+r) := by
  have b : Sum (avoid ids H) (List.replicate r T) y 0 := by
    have f : Sum (avoid ids H) (List.replicate r T) y ((List.replicate r T).length*0) := by
      apply flat
      intro c h
      obtain ⟨_,rfl⟩ := List.mem_replicate.mp h
      exact ⟨y,p,Nat.ne_of_lt (g.visible y p),e.refl _ p⟩
    simpa using f
  have k := across e v p u z d p
  have t : Sum (avoid ids H) (tops ids T r) y n :=
    Residual.sumAppend.mpr ⟨_,_,k,b,by omega⟩
  simpa [tops,Nat.add_assoc] using addTop (T:=T) t a

#print axioms crosses
end ForkPareto
end Envelope

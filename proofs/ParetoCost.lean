import ParetoCut
namespace Envelope
namespace ForkPareto
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight ForkReturn
variable {r : Nat}

theorem basePart (a : tops ids T r⊆w) : ids⊆w := List.Subset.trans topPart a

theorem visibleBill (g : Bound (AuditWalk.visible ids) H T)
    (a : tops ids T r⊆w) (d : ids.Nodup) (l : ids.length+r≤w.length)
    (f : Limit (AuditWalk.visible ids) H i (ids.length+r+1)) (v : y∈ids)
    (p : Sum (J ids w T H) (ForkLadder.upper (tops ids T r) T) y n) :
    Before ((ids.length+r)*2+1) i n y := by
  rw [tops,ForkLadder.upper,List.map_append] at p
  obtain ⟨j,k,t,u,rfl⟩ := Residual.sumAppend.mp p
  have h := visibleCost g (basePart a) d l f v t
  have m : (ForkLadder.upper (List.replicate r T) T).length*1≤k := by
    apply (minimum u ?_).1
    intro b p n h
    obtain ⟨x,z,rfl⟩ := List.mem_map.mp p
    rcases topLow g (a (List.mem_append_right _ z)) (g.visible _ v) h with ⟨_,_,q⟩|q <;> omega
  simp only [ForkLadder.upper,List.length_map,List.length_replicate] at m
  unfold Before at *
  omega

theorem fresh (g : Bound (AuditWalk.visible ids) H T) (m : Many (AuditWalk.visible ids))
    (a : tops ids T r⊆w) (b : T≤c) (p : Sum (J ids w T H) (ForkLadder.upper (tops ids T r) T) c n) :
    (ids.length+r)*2≤n := by
  suffices h : (ForkLadder.upper (tops ids T r) T).length*2≤n from by simpa [ForkLadder.upper,tops] using h
  apply (minimum p ?_).1
  intro x u k t
  obtain ⟨y,h,rfl⟩ := List.mem_map.mp u
  obtain ⟨z,v,d⟩ := RankedFork.other m y
  obtain ⟨_,e,_⟩ := entry p (List.mem_map.mpr ⟨_,topPart v,rfl⟩)
  rcases freshTop g (a h) b t with (rfl|rfl)|q
  · exact (privateTip g (basePart a v) d.symm (.inl rfl) e).elim
  · exact (privateTip g (basePart a v) d.symm (.inr rfl) e).elim
  exact q.1

#print axioms visibleBill
#print axioms fresh
end ForkPareto
end Envelope

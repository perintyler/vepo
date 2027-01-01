import SkewInput
namespace Envelope
namespace ForkSkew
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight
variable {r : Nat}

theorem save (e : UnitRows (visible ids) H) (d : ids.Nodup) (v : y∈ids) :
    ∃ m, Sum (J ids w T H) (extra ids T i) y m ∧
      m+ForkToll.bonus i y=(extra ids T i).length*2 := by
  have alt : ∀ x∈ForkWeight.later ids i, x≠y → J ids w T H (ForkLadder.code T (mid x)) y 2 := by
    intro x h f
    exact ForkLadder.step (by simp [ForkLadder.labels,(extraMem.mp h).1]) (by simp [parents])
      (ForkLadder.step (r:=helper x) (by simp [ForkLadder.labels,(extraMem.mp h).1]) (by simp [parents,v,Ne.symm f])
        (.old (e.refl y v)))
  unfold ForkToll.bonus
  split
  · rename_i z
    have u := extraMem.mpr ⟨v,z⟩
    obtain ⟨m,p,g⟩ := specialSum (f:=fun x => ForkLadder.code T (mid x)) (m:=1)
      (d.sublist List.filter_sublist) u (ForkLadder.step (by simp [ForkLadder.labels,v]) List.mem_cons_self (.old (e.refl y v))) alt
    exact ⟨m,p,by rw [extra,middle,List.length_map,ForkWeight.later];omega⟩
  rename_i z
  refine ⟨_,flat ?_,Nat.add_zero _⟩
  intro x h
  obtain ⟨a,u,rfl⟩ := List.mem_map.mp h
  exact alt a u fun r => z (r ▸ (extraMem.mp u).2)

theorem pay (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (d : ids.Nodup) (v : y∈ids) (p : Sum (J ids w T H) (extra ids T i) y n) :
    (extra ids T i).length*2≤n+ForkToll.bonus i y := by
  have b := g.visible y v
  have t : ∀ x∈ForkWeight.later ids i, x≠y → ∀ k, J ids w T H (ForkLadder.code T (mid x)) y k → 2≤k := by
    intro x u t k r
    rcases viaLow g (extraMem.mp u).1 b r with ⟨m,a,q⟩|⟨_,_,q⟩
    · have z : m≠0 := fun l => t (e.zero _ _ (l ▸ a))
      omega
    omega
  unfold ForkToll.bonus
  split
  · rename_i z
    have u := extraMem.mpr ⟨v,z⟩
    have h := specialMin (f:=fun x => ForkLadder.code T (mid x)) (m:=1)
      (d.sublist List.filter_sublist) u (by
        intro k r
        rcases viaLow g v b r with ⟨_,_,q⟩|⟨_,_,q⟩ <;> omega) t p
    rw [extra,middle,List.length_map,ForkWeight.later]
    omega
  rename_i z
  rw [Nat.add_zero]
  apply (minimum p ?_).1
  intro x h
  obtain ⟨a,u,rfl⟩ := List.mem_map.mp h
  exact t a u fun r => z (r ▸ (extraMem.mp u).2)

#print axioms save
#print axioms pay
end ForkSkew
end Envelope

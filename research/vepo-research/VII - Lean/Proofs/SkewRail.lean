import SkewBonus
namespace Envelope
namespace ForkSkew
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight
variable {r : Nat}

def Far (ids : Word) (H : Row) (k : Nat) :=
  ∀ x y, x∈ids → y∈ids → x≠y → ∀ n, H x y n → k<n

theorem railCost (e : UnitRows (visible ids) H) (v : y∈ids) (b : n≤w.length) :
    J ids w T H (ForkLadder.code T (rail n)) y (n+2) := by
  induction n with
  | zero =>
    exact ForkLadder.step (by simp [ForkLadder.labels]) (List.mem_map.mpr ⟨y,v,rfl⟩)
      (ForkLadder.step (by simp [ForkLadder.labels,v]) List.mem_cons_self (.old (e.refl y v)))
  | succ n ih =>
    exact ForkLadder.step (by simp [ForkLadder.labels];omega) (List.mem_singleton.mpr rfl) (ih (by omega))

theorem detour (e : UnitRows (visible ids) H) (d : ids.Nodup) (a : ids⊆w) (v : y∈ids) :
    ∃ n, Sum (J ids w T H) (ForkLadder.upper ids T) y n ∧ n+1=ids.length*1+(w.length+4) := by
  apply specialSum (f:=fun x => ForkLadder.code T (tip x)) d v
  · exact ForkLadder.step (by simp [ForkLadder.labels,a v]) List.mem_cons_self
      (ForkLadder.step (by simp [ForkLadder.labels,a v]) (by simp [parents]) (railCost e v (Nat.le_refl _)))
  intro x h f
  exact ForkLadder.step (by simp [ForkLadder.labels,a h]) (by simp [parents,v,Ne.symm f]) (.old (e.refl y v))

theorem topCost (g : Bound (visible ids) H T) (v : y∈ids) (a : ids⊆w)
    (f : Far ids H k) (l : k≤w.length+2) (p : J ids w T H (ForkLadder.code T (tip y)) y n) :
    k+2≤n := by
  have b := g.visible y v
  rcases viaTip g (a v) p with h|h|⟨m,⟨x,u,d,t⟩,r⟩|q|⟨⟨z,h⟩,_⟩|⟨x,u,m,r,o⟩
  · have := tall T (tip y);omega
  · have := tall T (ForkLadder.Label.via y);omega
  · have := f _ _ u v d _ t
    omega
  · omega
  · have := tall T (rail z);omega
  rcases viaLow g u b r with ⟨_,_,q⟩|⟨_,_,q⟩ <;> omega

#print axioms detour
#print axioms topCost
end ForkSkew
end Envelope

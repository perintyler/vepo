import LadderSum
namespace Envelope
namespace ForkLadder
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open Label
variable {r : Label}

theorem hiddenCost (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (v : i∉ids) (b : i<T) (u : x∈ids)
    (p : J ids w T H (code T (mid x)) i n) :
    2≤n ∧ (n=2 → H x i 1) := by
  rcases viaLow g u b p with ⟨m,t,d⟩|⟨m,⟨y,r,_,t⟩,d⟩
  · have z : m≠0 := by
      rintro rfl
      exact v (e.zero _ _ t ▸ u)
    exact ⟨by omega,fun h => (show m=1 by omega) ▸ t⟩
  have z : m≠0 := by
    rintro rfl
    exact v (e.zero _ _ t ▸ r)
  exact ⟨by omega,by intro;omega⟩

theorem hiddenTop (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (v : i∉ids) (b : i<T) (u : x∈w)
    (p : J ids w T H (code T (tip x)) i n) : 2≤n := by
  rcases topLow g u b p with ⟨m,⟨y,r,_,t⟩,d⟩|z
  · have z : m≠0 := by
      rintro rfl
      exact v (e.zero _ _ t ▸ r)
    omega
  omega

theorem hiddenRaw (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (v : i∉ids) (b : i<T) (u : x∈raw ids w T) (p : J ids w T H x i n) :
    2≤n := by
  rcases List.mem_append.mp u with a|a
  · obtain ⟨y,t,rfl⟩ := List.mem_map.mp a
    exact (hiddenCost g e v b t p).1
  obtain ⟨y,t,rfl⟩ := List.mem_map.mp a
  exact hiddenTop g e v b t p

theorem anchorSum : Sum (J ids w T H) (raw ids w T) T ((raw ids w T).length*2) := by
  apply flat
  intro a p
  have u : J ids w T H T T 0 :=
    .self ((existsLabel (r:=anchor) (ids:=ids) (w:=w) (T:=T)).mpr (by simp [labels]))
  rcases List.mem_append.mp p with p|p
  · obtain ⟨x,v,rfl⟩ := List.mem_map.mp p
    exact step (by simp [labels,v]) (by simp [parents])
      (step (r:=helper x) (by simp [labels,v]) List.mem_cons_self u)
  obtain ⟨x,v,rfl⟩ := List.mem_map.mp p
  exact step (by simp [labels,v]) List.mem_cons_self
    (step (by simp [labels,v]) List.mem_cons_self u)

#print axioms hiddenRaw
#print axioms anchorSum
end ForkLadder
end Envelope

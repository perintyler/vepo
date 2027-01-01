import SkewRail
namespace Envelope
namespace ForkSkew
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight
variable {r : Nat}

theorem rootAll (a : ids⊆w) : Sum (J ids w T H) (inputs ids T i r) T ((inputs ids T i r).length*2) := by
  apply flat
  intro x f
  have u : J ids w T H T T 0 :=
    .self ((existsLabel (r:=anchor) (ids:=ids) (w:=w) (T:=T)).mpr (by simp [ForkLadder.labels]))
  rcases List.mem_append.mp (ForkRepeat.subset a (mem.mp f)) with p|p
  · obtain ⟨x,v,rfl⟩ := List.mem_map.mp p
    exact ForkLadder.step (by simp [ForkLadder.labels,v]) (by simp [parents])
      (ForkLadder.step (r:=helper x) (by simp [ForkLadder.labels,v]) List.mem_cons_self u)
  obtain ⟨x,v,rfl⟩ := List.mem_map.mp p
  exact ForkLadder.step (by simp [ForkLadder.labels,v]) List.mem_cons_self
    (ForkLadder.step (by simp [ForkLadder.labels,v]) List.mem_cons_self u)


theorem requireAll (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (s : Domain ids B i h) (b : i<T) (a : ids⊆w)
    (p : Picks (J ids w T H) (inputs ids T i r) i) :
    linked ids H i ∧ Far ids H (ids.length+r+1) ∧ ids.length+r+1≤w.length+2 := by
  obtain ⟨_,n,t⟩ := p
  obtain ⟨m,h⟩ := minimum t.1
    (fun _ u _ z => hiddenRaw g e s.invisible b (ForkRepeat.subset a (mem.mp u)) z)
  have f := t.2 _ _ (rootAll a)
  unfold Before at f
  have eq : n=(inputs ids T i r).length*2 := by omega
  have lower : ∀ y∈ids, ∀ k, Sum (J ids w T H) (ForkLadder.upper ids T) y k →
      ids.length*2+r+2≤k := by
    intro y v k z
    obtain ⟨c,o,l⟩ := discount (w:=w) (r:=r) (T:=T) e s.clean v
    obtain ⟨u,j,d⟩ := save (w:=w) (i:=i) (T:=T) e s.clean v
    have q := t.2 y (c+k+u) (Residual.sumAppend.mpr
      ⟨_,_,Residual.sumAppend.mpr ⟨_,_,o,z,rfl⟩,j,rfl⟩)
    have neq : i≠y := fun r => s.invisible (r.symm ▸ v)
    simp only [inputs,trial,ForkLadder.upper,List.length_append,List.length_map] at eq
    unfold Before at q
    unfold ForkToll.bonus at d
    split at d <;> omega
  refine ⟨?_,?_,?_⟩
  · intro x u
    exact (hiddenCost g e s.invisible b u (h eq _ (mem.mpr (trialMem.mpr
      (List.mem_append_left _ (List.mem_map.mpr ⟨_,u,rfl⟩)))))).2 rfl
  · intro x y u v d k l
    have := lower y v _ (addTop (across e u v d l s.clean v) a)
    omega
  obtain ⟨x,u,_⟩ := RankedFork.other s.many i
  obtain ⟨k,v,d⟩ := detour (T:=T) e s.clean a u
  have := lower x u k v
  omega

#print axioms requireAll
end ForkSkew
end Envelope

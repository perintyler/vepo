import RepeatBest
namespace Envelope
namespace ForkRepeat
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label
variable {r : Nat}

theorem rootCost (a : ids⊆w) : Sum (J ids w T H) (trial ids T r) T ((trial ids T r).length*2) := by
  apply flat
  intro x f
  have u : J ids w T H T T 0 :=
    .self ((existsLabel (r:=anchor) (ids:=ids) (w:=w) (T:=T)).mpr (by simp [ForkLadder.labels]))
  rcases List.mem_append.mp (subset a f) with p|p
  · obtain ⟨x,v,rfl⟩ := List.mem_map.mp p
    exact ForkLadder.step (by simp [ForkLadder.labels,v]) (by simp [parents])
      (ForkLadder.step (r:=helper x) (by simp [ForkLadder.labels,v]) List.mem_cons_self u)
  obtain ⟨x,v,rfl⟩ := List.mem_map.mp p
  exact ForkLadder.step (by simp [ForkLadder.labels,v]) List.mem_cons_self
    (ForkLadder.step (by simp [ForkLadder.labels,v]) List.mem_cons_self u)

theorem must (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (v : i∉ids) (b : i<T) (a : ids⊆w) (d : ids.Nodup)
    (p : Picks (J ids w T H) (trial ids T r) i) :
    Limit (visible ids) H i (ids.length+r+1) ∧ linked ids H i := by
  obtain ⟨_,n,t⟩ := p
  obtain ⟨m,h⟩ := minimum t.1 (fun _ u _ z => hiddenRaw g e v b (subset a u) z)
  have f := t.2 _ _ (rootCost a)
  unfold Before at f
  have eq : n=(trial ids T r).length*2 := by omega
  constructor
  · intro x y u j k p l
    obtain ⟨c,o,z⟩ := discount (w:=w) (r:=r) (T:=T) e d j
    have s := addTop (T:=T) (across e u j k l d j) a
    have q := t.2 y (c+(p+ids.length)) (Residual.sumAppend.mpr ⟨_,_,o,s,rfl⟩)
    simp only [trial,ForkLadder.upper,List.length_append,List.length_map] at eq
    unfold Before at *
    omega
  intro x u
  exact (hiddenCost g e v b u (h eq _ (trialMem.mpr (List.mem_append_left _
    (List.mem_map.mpr ⟨_,u,rfl⟩))))).2 rfl

theorem shared (a : ids⊆w) (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (v : i∉ids) (b : i<T) (p : linked ids H i)
    (q : Picks (J ids w T H) (ForkLadder.upper ids T) i) :
    Direct (visible ids) H i := by
  obtain ⟨_,n,r⟩ := q
  have lo := (minimum (k:=2) r.1 (by
    intro z m k h
    obtain ⟨x,f,rfl⟩ := List.mem_map.mp m
    exact hiddenTop g e v b (a f) h)).1
  refine ⟨p,?_⟩
  intro x y u f d c _ t z
  have h := r.2 c _ (addTop (ForkPool.pair (w:=ids) u f d t z) a)
  simp only [ForkLadder.upper,List.length_map] at lo
  unfold Before at h
  omega

#print axioms must
#print axioms shared
end ForkRepeat
end Envelope

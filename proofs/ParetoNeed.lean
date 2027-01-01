import ParetoForce
namespace Envelope
namespace ForkPareto
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkLadder ForkLadder.Label ForkRepeat ForkWeight ForkReturn
variable {r : Nat}

theorem must (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (v : i∉ids) (b : i<T) (a : tops ids T r⊆w) (d : ids.Nodup)
    (p : Picks (J ids w T H) (inputs ids T r) i) :
    Limit (visible ids) H i (ids.length+r+1) ∧ linked ids H i := by
  obtain ⟨_,n,t⟩ := p
  obtain ⟨m,h⟩ := minimum t.1 (fun _ u _ z => hiddenRaw g e v b (fits a u) z)
  have f := t.2 _ _ (root a)
  unfold Before at f
  have eq : n=(inputs ids T r).length*2 := by omega
  constructor
  · intro x y u j k p l
    obtain ⟨c,o,z⟩ := fallback (w:=w) (T:=T) e d j
    have s := crosses g e d a u j k l
    have q := t.2 y (c+(p+ids.length+r)) (Residual.sumAppend.mpr ⟨_,_,o,s,rfl⟩)
    simp only [inputs,ForkLadder.raw,tops,middle,ForkLadder.upper,List.length_append,List.length_map,List.length_replicate] at eq
    unfold Before at *
    omega
  intro x u
  exact (hiddenCost g e v b u (h eq _ (List.mem_append_left _ (List.mem_map.mpr ⟨_,u,rfl⟩)))).2 rfl

theorem shared (a : tops ids T r⊆w) (g : Bound (visible ids) H T) (e : UnitRows (visible ids) H)
    (v : i∉ids) (b : i<T) (p : linked ids H i)
    (q : Picks (J ids w T H) (ForkLadder.upper (tops ids T r) T) i) :
    Direct (visible ids) H i := by
  obtain ⟨_,n,best⟩ := q
  have lo := (minimum (k:=2) best.1 (by
    intro z m k h
    obtain ⟨x,f,rfl⟩ := List.mem_map.mp m
    exact hiddenTop g e v b (a f) h)).1
  refine ⟨p,?_⟩
  intro x y u f d c _ t z
  have h := best.2 c _ (addTop (ForkPool.pair (w:=tops ids T r) u f d t z) a)
  simp only [ForkLadder.upper,List.length_map] at lo
  unfold Before at h
  omega

#print axioms must
#print axioms shared
end ForkPareto
end Envelope

import ExitInsert
namespace Envelope
namespace ForkExit
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}

theorem survivors (s : Space ids B i h z j) (l : B≤T) (p : separates q B i h)
    (u : a∈ids) (v : b∈ids) (d : a≠b) :
    ¬Exact (base q B i) (more q B i j a b) (kept q B i) := by
  rcases change s l (paired u v) (badPair s u v d) p with e|e
  · obtain ⟨x,hx,h1,h2⟩ := outside s a b
    obtain ⟨y,r,t⟩ := rawSolo s l p hx
    rcases (pairHit s l u v e).2.2 y r with g|g
    · exact (h1 (t.2 _ u g).symm).elim
    exact (h2 (t.2 _ v g).symm).elim
  exact e

theorem meets (s : Space ids B i h z j) (l : B≤T) (p : separates q B i h)
    (u : a∈ids) (v : b∈ids) (d : a≠b) (r : y∈kept q B i) :
    hit (base q B i) i y a ∨ hit (base q B i) i y b :=
  (pairHit s l u v (survivors s l p u v d)).2.2 y r

theorem removedSolo (s : Space ids B i h z j) (l : B≤T) (p : separates q B i h)
    (u : x∈ids) (t : single ids (base q B i) i y x) : y∉kept q B i := by
  intro r
  obtain ⟨a,h1,b,h2,f,g,d⟩ := (across s u).three.2
  rcases meets s l p h1 h2 d r with e|e
  · exact f (t.2 _ h1 e)
  exact g (t.2 _ h2 e)

theorem omitted (s : Space ids B i h z j) (l : B≤T) (p : separates q B i h)
    (x : Nat) : ∃ y∈kept q B i, ¬hit (base q B i) i y x := by
  obtain ⟨a,u,b,v,_,_,d⟩ := s.three.2
  obtain ⟨t,⟨n,g,h⟩,_⟩ := pairHit s l u v (survivors s l p u v d)
  apply Classical.byContradiction
  intro r
  have m : ∀ y∈kept q B i, hit (base q B i) i y x :=
    fun y hy => Classical.byContradiction fun k => r ⟨y,hy,k⟩
  obtain ⟨k,b',e⟩ := saving ⟨g,h _⟩ m
  have := h x k b'
  exact t (List.length_eq_zero_iff.mp (by omega))

#print axioms survivors
#print axioms removedSolo
#print axioms omitted
end ForkExit
end Envelope

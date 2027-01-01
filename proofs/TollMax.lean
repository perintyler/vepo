import ExitPrice
namespace Envelope
namespace ForkToll
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open ForkExit
variable {A : Row} {q : Question ids T}

theorem freshKept (s : Space ids B i h z j) (l : B≤T)
    (p : ForkExit.separates q B i h) (v : a∈ForkExit.kept q B i) : q.ext.fresh a := by
  rcases q.ok _ (within v) with o|f
  · have f : ¬q.ext.fresh a :=
      fun e => Nat.not_le_of_gt (Nat.lt_of_lt_of_le (s.low _ o) l) (q.later _ e)
    have self : ∀ b∈ids, ForkExit.hit (ForkExit.base q B i) i a b → b=a := by
      rintro b u ⟨k,r,_⟩
      cases r with
      | old g =>
        rcases path s normal g.2 with ⟨t,_⟩|⟨e,_⟩
        · exact t.symm
        exact (s.invisible ((RankedFork.edge.mp e).2.2 ▸ u)).elim
      | self h => exact (f h).elim
      | step h _ _ => exact (f h).elim
    obtain ⟨x,hx,y,hy,u,t,d⟩ := (across s o).three.2
    rcases meets s l p hx hy d v with r|r
    · exact (u (self _ hx r)).elim
    exact (t (self _ hy r)).elim
  exact f

theorem stable (s : Space ids B i h z j) (l : B≤T) (p : ForkExit.separates q B i h)
    (f : Bound (visible ids) (expose ids es) T)
    (m : ForkPool.sub (ForkExit.base q B i) (Path q.ext (expose ids es))) :
    maxima (Path q.ext (expose ids es)) q.word=ForkExit.kept q B i := by
  classical
  apply List.filter_congr
  intro y hy
  apply Bool.eq_iff_iff.mpr
  simp only [decide_eq_true_eq]
  constructor
  · rintro a x u d ⟨k,g⟩
    exact a x u d ⟨k,m _ _ _ g⟩
  intro a x u d b
  have v : y∈ForkExit.kept q B i := List.mem_filter.mpr ⟨hy,decide_eq_true a⟩
  have fresh := freshKept s l p v
  have c : column (expose ids es) (expose ids (graph ids B i)) y y := by
    intro x n e
    exact (Nat.not_le_of_gt (f.2 _ _ _ e).2 (q.later _ fresh)).elim
  obtain ⟨k,t⟩ := b
  exact a x u d ⟨k,lift c (.inl rfl) _ _ t⟩

#print axioms freshKept
#print axioms stable
end ForkToll
end Envelope

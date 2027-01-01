import LadderRoutes
namespace Envelope
namespace ForkLadder
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open Label
variable {r : Label}

theorem viaMid (g : Bound (visible ids) H T) (u : x∈ids)
    (p : J ids w T H (code T (mid x)) c n) :
    (c=code T (mid x) ∧ n=0) ∨ (c=code T (helper x) ∧ n=1) ∨
    (∃ m, H x c m ∧ n=m+1) ∨ (c=T ∧ n=2) ∨
    ∃ m, avoid ids H x c m ∧ n=m+2 := by
  rw [J,branch (sep g late) (existsLabel.mpr (by simp [labels,u])),rowLaw,parents] at p
  rcases p with h|⟨a,v,k,r,rfl⟩
  · exact .inl h
  right
  simp at v
  rcases v with v|v <;> subst a
  · exact .inr (.inl ⟨k,(fromOld (sep g late) u).mp r,rfl⟩)
  rw [branch (sep g late) (existsLabel.mpr (by simp [labels,u])),rowLaw,parents] at r
  rcases r with ⟨e,rfl⟩|⟨y,d,m,t,rfl⟩
  · exact .inl ⟨e,rfl⟩
  right;right
  rcases List.mem_cons.mp d with d|d
  · subst y
    change J ids w T H (code T anchor) c m at t
    rw [J,branch (sep g late) (existsLabel.mpr (by simp [labels])),rowLaw,parents] at t
    simp [code] at t
    exact .inl ⟨t.1,by omega⟩
  obtain ⟨v,f⟩ := List.mem_filter.mp d
  exact .inr ⟨m,⟨_,v,of_decide_eq_true f,(fromOld (sep g late) v).mp t⟩,rfl⟩

theorem viaLow (g : Bound (visible ids) H T) (u : x∈ids)
    (b : c<T) (p : J ids w T H (code T (mid x)) c n) :
    (∃ m, H x c m ∧ n=m+1) ∨ ∃ m, avoid ids H x c m ∧ n=m+2 := by
  rcases viaMid g u p with h|h|h|h|h
  · have := tall T (mid x);omega
  · have := tall T (helper x);omega
  · exact .inl h
  · omega
  exact .inr h

theorem topLow (g : Bound (visible ids) H T) (u : x∈w)
    (b : c<T) (p : J ids w T H (code T (tip x)) c n) :
    (∃ m, avoid ids H x c m ∧ n=m+1) ∨ w.length+3≤n := by
  rcases viaTip g u p with h|h|h|h|⟨⟨z,d⟩,_⟩|⟨_,_,_,_,t⟩
  · have := tall T (tip x);omega
  · have := tall T (via x);omega
  · exact .inl h
  · omega
  · have := tall T (rail z);omega
  exact .inr (by omega)

#print axioms viaLow
#print axioms topLow
end ForkLadder
end Envelope

import LadderCut
namespace Envelope
namespace ForkLadder
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open Label
variable {r : Label}

theorem along (g : Bound (visible ids) H T) (l : k≤w.length)
    (p : J ids w T H (code T (rail k)) c n) :
    (∃ z, c=code T (rail z)) ∨
    ∃ x∈ids, ∃ m, J ids w T H (code T (mid x)) c m ∧ n=m+k+1 := by
  induction k generalizing n with
  | zero =>
    rw [J,branch (sep g late) (existsLabel.mpr (by simp [labels])),rowLaw,parents] at p
    rcases p with ⟨rfl,_⟩|⟨a,v,d⟩
    · exact .inl ⟨_,rfl⟩
    obtain ⟨x,h,rfl⟩ := List.mem_map.mp v
    exact .inr ⟨x,h,d⟩
  | succ k ih =>
    rw [J,branch (sep g late) (existsLabel.mpr (by simp [labels];omega)),rowLaw,parents] at p
    rcases p with ⟨rfl,_⟩|⟨a,v,m,t,rfl⟩
    · exact .inl ⟨_,rfl⟩
    obtain rfl := List.mem_singleton.mp v
    rcases ih (by omega) t with h|⟨x,p,j,r,e⟩
    · exact .inl h
    exact .inr ⟨x,p,j,r,by omega⟩

theorem viaTip (g : Bound (visible ids) H T) (u : x∈w)
    (p : J ids w T H (code T (tip x)) c n) :
    (c=code T (tip x) ∧ n=0) ∨ (c=code T (via x) ∧ n=1) ∨
    (∃ m, avoid ids H x c m ∧ n=m+1) ∨
    (c=T ∧ n=2) ∨ ((∃ z, c=code T (rail z)) ∧ 2≤n) ∨
    ∃ y∈ids, ∃ m, J ids w T H (code T (mid y)) c m ∧ n=m+w.length+3 := by
  rw [J,branch (sep g late) (existsLabel.mpr (by simp [labels,u])),rowLaw,parents] at p
  rcases p with h|⟨a,v,k,r,rfl⟩
  · exact .inl h
  right
  rcases List.mem_cons.mp v with rfl|a
  · rw [branch (sep g late) (existsLabel.mpr (by simp [labels,u])),rowLaw,parents] at r
    rcases r with ⟨e,rfl⟩|⟨y,d,m,t,rfl⟩
    · exact .inl ⟨e,rfl⟩
    right;right
    simp at d
    rcases d with d|d <;> subst y
    · change J ids w T H (code T anchor) c m at t
      rw [J,branch (sep g late) (existsLabel.mpr (by simp [labels])),rowLaw,parents] at t
      simp [code] at t
      exact .inl ⟨t.1,by omega⟩
    rcases along g (Nat.le_refl _) t with q|⟨y,h,n,m,e⟩
    · exact .inr (.inl ⟨q,by omega⟩)
    exact .inr (.inr ⟨y,h,n,m,by omega⟩)
  obtain ⟨v,d⟩ := List.mem_filter.mp a
  exact .inr (.inl ⟨k,⟨_,v,of_decide_eq_true d,(fromOld (sep g late) v).mp r⟩,rfl⟩)

#print axioms along
#print axioms viaTip
end ForkLadder
end Envelope

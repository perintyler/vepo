import LadderMid
namespace Envelope
namespace ForkLadder
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open Label
variable {r : Label}

theorem freshTop (g : Bound (visible ids) H T) (u : x∈w)
    (b : T≤c) (p : J ids w T H (code T (tip x)) c n) :
    (c=code T (tip x) ∨ c=code T (via x)) ∨
    (2≤n ∧ (c=T ∨ (∃ z, c=code T (rail z)) ∨
      ∃ y∈ids, ∃ m, J ids w T H (code T (mid y)) c m ∧ n=m+w.length+3)) := by
  rcases viaTip g u p with h|h|⟨_,⟨_,_,_,v⟩,_⟩|h|⟨v,d⟩|⟨y,a,m,r,t⟩
  · exact .inl (.inl h.1)
  · exact .inl (.inr h.1)
  · exact (Nat.not_le_of_gt (g.row _ _ _ v).2 b).elim
  · exact .inr ⟨by omega,.inl h.1⟩
  · exact .inr ⟨d,.inr (.inl v)⟩
  exact .inr ⟨by omega,.inr (.inr ⟨y,a,m,r,t⟩)⟩

theorem privateTip (g : Bound (visible ids) H T) (u : x∈w) (d : x≠y)
    (v : r=tip y ∨ r=via y) (p : J ids w T H (code T (tip x)) (code T r) n) : False := by
  rcases freshTop g u (tall _ r) p with h|⟨_,h|⟨z,h⟩|⟨a,_,_,b,_⟩⟩
  · rcases v with rfl|rfl <;> simp [Ne.symm d] at h
  · rcases v with rfl|rfl <;> simp [code] at h <;> omega
  · rcases v with rfl|rfl <;> simp at h
  have z := age g b
  rcases v with rfl|rfl <;> simp [level] at z <;> omega

theorem commonTop (g : Bound (visible ids) H T) (m : Many (visible ids)) (a : ids⊆w)
    (s : Sum (J ids w T H) (upper w T) c n) :
    ∀ x∈w, c≠code T (tip x) ∧ c≠code T (via x) := by
  intro x _
  obtain ⟨y,u,d⟩ := RankedFork.other m x
  obtain ⟨_,h,_⟩ := entry s (List.mem_map.mpr ⟨_,a u,rfl⟩)
  constructor
  · rintro rfl
    exact privateTip g (a u) d.symm (.inl rfl) h
  rintro rfl
  exact privateTip g (a u) d.symm (.inr rfl) h

#print axioms commonTop
end ForkLadder
end Envelope

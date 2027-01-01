import LadderFresh
namespace Envelope
namespace ForkLadder
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
open Label
variable {r : Label}

theorem minimum (p : Sum H w c n) (h : ∀ x∈w, ∀ m, H x c m → k≤m) :
    w.length*k≤n ∧ (n=w.length*k → ∀ x∈w, H x c k) := by
  induction w generalizing n with
  | nil => simp
  | cons x w ih =>
    obtain ⟨a,b,u,v,rfl⟩ := p
    obtain ⟨t,e⟩ := ih v (fun _ r => h _ (List.mem_cons_of_mem _ r))
    have := h _ List.mem_cons_self _ u
    rw [List.length_cons,Nat.succ_mul]
    refine ⟨by omega,?_⟩
    intro l y z
    rcases List.mem_cons.mp z with rfl|r
    · exact (show a=k by omega) ▸ u
    exact e (by omega) y r

theorem twoTop (g : Bound (visible ids) H T) (m : Many (visible ids)) (a : ids⊆w)
    (b : T≤c) (s : Sum (J ids w T H) (upper w T) c n) :
    (upper w T).length*2≤n := by
  apply (minimum s ?_).1
  intro y u k r
  obtain ⟨x,v,rfl⟩ := List.mem_map.mp u
  exact ((freshTop g v b r).resolve_left
    (fun e => e.elim (commonTop g m a s x v).1 (commonTop g m a s x v).2)).1

theorem twoRaw (g : Bound (visible ids) H T) (m : Many (visible ids)) (a : ids⊆w)
    (d : ids.Nodup) (b : T≤c) (s : Sum (J ids w T H) (raw ids w T) c n) :
    (raw ids w T).length*2≤n := by
  obtain ⟨u,v,p,t,rfl⟩ := Residual.sumAppend.mp s
  have q := twoTop g m a b t
  have l := d.length_le_of_subset a
  have r := ForkPool.many m
  rw [raw,List.length_append]
  by_cases f : ∀ y∈middle ids T, ∀ k, J ids w T H y c k → 2≤k
  · have := (minimum p f).1
    omega
  have e : ∃ x∈ids, c=code T (mid x) ∨ c=code T (helper x) := by
    apply Classical.byContradiction
    intro z
    apply f
    intro y h k t
    obtain ⟨x,hx,rfl⟩ := List.mem_map.mp h
    rcases viaMid g hx t with h|h|⟨_,v,_⟩|h|⟨_,_,h⟩
    · exact (z ⟨x,hx,.inl h.1⟩).elim
    · exact (z ⟨x,hx,.inr h.1⟩).elim
    · exact (Nat.not_le_of_gt (g.row _ _ _ v).2 b).elim
    · omega
    omega
  obtain ⟨x,_,e⟩ := e
  have four : (upper w T).length*4≤v := by
    apply (minimum t ?_).1
    intro y h k z
    obtain ⟨i,hi,rfl⟩ := List.mem_map.mp h
    rcases freshTop g hi b z with h|⟨_,h|⟨j,h⟩|⟨_,_,_,_,h⟩⟩
    · rcases e with rfl|rfl <;> simp at h
    · rcases e with rfl|rfl <;> simp only [code] at h <;> omega
    · rcases e with rfl|rfl <;> simp at h
    omega
  simp only [upper,middle,List.length_map] at four ⊢
  omega

#print axioms minimum
#print axioms twoTop
#print axioms twoRaw
end ForkLadder
end Envelope

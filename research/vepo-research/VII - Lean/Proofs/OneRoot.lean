import OneOld
namespace Envelope
namespace ForkOne
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

theorem leftHigh (g : Bound (visible ids) H T) (p : x∈ids) (b : T≤c)
    (s : Path (build ids w T) H (src T x) c n) :
    (c=src T x ∧ n=0) ∨ ((c=T+1 ∨ c=T+3) ∧ n=1) ∨ (c=T ∧ n=2) := by
  rcases (viaSrc g p).mp s with a|a|a|⟨_,(h|⟨_,_,_,h,_⟩),_⟩
  · exact .inl a
  · exact .inr (.inl a)
  · exact .inr (.inr a)
  all_goals exact (Nat.not_le_of_gt (g.row _ _ _ h).2 b).elim

theorem rightHigh (g : Bound (visible ids) H T) (p : x∈w) (b : T≤c)
    (s : Path (build ids w T) H (skipID T x) c n) :
    (c=skipID T x ∧ n=0) ∨ (c=T+2 ∧ n=1) ∨ (c=T ∧ n=2) := by
  rcases (viaSkip g p).mp s with a|a|a|⟨_,⟨_,_,_,h⟩,_⟩
  · exact .inl a
  · exact .inr (.inl a)
  · exact .inr (.inr a)
  exact (Nat.not_le_of_gt (g.row _ _ _ h).2 b).elim

theorem only (g : Bound (visible ids) H T) (m : Many (visible ids)) (u : ids⊆w)
    (b : T≤c) (s : Sum (Path (build ids w T) H) (tips ids w T) c n) : c=T := by
  obtain ⟨x,_,v,_,_⟩ := m
  obtain ⟨_,p,_⟩ := entry s (List.mem_append_left _ (List.mem_map.mpr ⟨_,v,rfl⟩))
  obtain ⟨_,q,_⟩ := entry s (List.mem_append_right _ (List.mem_map.mpr ⟨_,u v,rfl⟩))
  have a := leftHigh g v b p
  have d := rightHigh g (u v) b q
  unfold src at a
  unfold skipID at d
  omega

theorem rootCost (g : Bound (visible ids) H T) :
    Sum (Path (build ids w T) H) (tips ids w T) T n ↔ n=(ids.length+w.length)*2 := by
  have a : ∀ x∈tips ids w T, ∀ n, Path (build ids w T) H x T n ↔ n=2 := by
    intro x p n
    rcases List.mem_append.mp p with l|l
    · obtain ⟨_,v,rfl⟩ := List.mem_map.mp l
      refine ⟨fun r => ?_,fun e => (viaSrc g v).mpr (.inr (.inr (.inl ⟨rfl,e⟩)))⟩
      have h := leftHigh g v (Nat.le_refl _) r
      unfold src at h
      omega
    obtain ⟨_,v,rfl⟩ := List.mem_map.mp l
    refine ⟨fun r => ?_,fun e => (viaSkip g v).mpr (.inr (.inr (.inl ⟨rfl,e⟩)))⟩
    have h := rightHigh g v (Nat.le_refl _) r
    unfold skipID at h
    omega
  have q : (tips ids w T).length=ids.length+w.length := by simp [tips]
  rw [←q]
  generalize tips ids w T=z at *
  clear q
  induction z generalizing n with
  | nil => simp [Sum]
  | cons x z ih =>
    have f := fun n => ih (n:=n) (fun _ m => a _ (List.mem_cons_of_mem _ m))
    rw [Sum]
    simp [a _ List.mem_cons_self,f]
    omega

#print axioms only
#print axioms rootCost
end ForkOne
end Envelope

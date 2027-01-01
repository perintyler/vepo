import OneRoutes
namespace Envelope
namespace ForkOne
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

theorem viaSrc (g : Bound (visible ids) H T) (p : x∈ids) :
    Path (build ids w T) H (src T x) c n ↔
    (c=src T x ∧ n=0) ∨ ((c=T+1 ∨ c=T+3) ∧ n=1) ∨ (c=T ∧ n=2) ∨
      ∃ m, fallback ids H x c m ∧ n=m+1 := by
  have f : (build ids w T).fresh (src T x) := parts.mpr (by exact .inr (.inr (.inr (.inr (.inl ⟨_,p,rfl⟩)))))
  rw [branch (sep g late) f,source]
  simp only [List.mem_cons,List.not_mem_nil,or_false,or_and_right,exists_or,exists_eq_left,
    fromOld (sep g late) p,hub g,arm g (show T<T+1 by omega) (by omega),fallback]
  grind

theorem viaSkip (g : Bound (visible ids) H T) (p : x∈w) :
    Path (build ids w T) H (skipID T x) c n ↔
    (c=skipID T x ∧ n=0) ∨ (c=T+2 ∧ n=1) ∨ (c=T ∧ n=2) ∨
      ∃ m, avoid ids H x c m ∧ n=m+1 := by
  have f : (build ids w T).fresh (skipID T x) := parts.mpr (by exact .inr (.inr (.inr (.inr (.inr ⟨_,p,rfl⟩)))))
  rw [branch (sep g late) f,missing]
  simp only [List.mem_cons,List.mem_filter,decide_eq_true_eq,or_and_right,exists_or,
    exists_eq_left,arm g (show T<T+2 by omega) (by omega)]
  have eq : (∃ y, (y∈ids ∧ y≠x) ∧ ∃ m, Path (build ids w T) H y c m ∧ n=m+1) ↔
      ∃ m, avoid ids H x c m ∧ n=m+1 := by
    constructor
    · rintro ⟨y,⟨v,d⟩,m,a,rfl⟩
      exact ⟨m,⟨y,v,d,(fromOld (sep g late) v).mp a⟩,rfl⟩
    rintro ⟨m,⟨y,v,d,a⟩,rfl⟩
    exact ⟨y,⟨v,d⟩,m,.old a,rfl⟩
  rw [eq]
  grind

#print axioms viaSrc
#print axioms viaSkip
end ForkOne
end Envelope

import DualCut
namespace Envelope
namespace ForkDual
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

theorem root (g : Bound (visible ids) H T) :
    Path (build ids w T) H T c n ↔ c=T ∧ n=0 := by
  rw [branch (sep g late) (parts.mpr (.inl rfl))]
  simp [build]

theorem viaArm (g : Bound (visible ids) H T) (p : x∈ids) :
    Path (build ids w T) H (arm T x) c n ↔ (c=arm T x ∧ n=0) ∨ (c=T ∧ n=1) := by
  rw [branch (sep g late) (freshArm p),armRow]
  simp only [List.mem_singleton,exists_eq_left,root g]
  grind

theorem viaMid (g : Bound (visible ids) H T) (p : x∈ids) :
    Path (build ids w T) H (mid T x) c n ↔
    (c=mid T x ∧ n=0) ∨ (c=arm T x ∧ n=1) ∨ (c=T ∧ n=2) ∨
    ∃ m, H x c m ∧ n=m+1 := by
  rw [branch (sep g late) (freshMid p),midRow]
  simp only [List.mem_cons,List.not_mem_nil,or_false,or_and_right,exists_or,exists_eq_left,
    fromOld (sep g late) p,viaArm g p]
  grind

theorem viaTop (g : Bound (visible ids) H T) (p : x∈w) :
    Path (build ids w T) H (top T x) c n ↔
    (c=top T x ∧ n=0) ∨
    ∃ y∈ids, y≠x ∧ ∃ k, Path (build ids w T) H (mid T y) c k ∧ n=k+1 := by
  rw [branch (sep g late) (freshTop p),topRow]
  apply or_congr_right
  constructor
  · rintro ⟨z,v,h⟩
    obtain ⟨y,a,rfl⟩ := List.mem_map.mp v
    simp at a
    exact ⟨_,a.1,a.2,h⟩
  rintro ⟨y,v,d,h⟩
  exact ⟨_,List.mem_map.mpr ⟨y,by simp [v,d],rfl⟩,h⟩

theorem oldMid (g : Bound (visible ids) H T) (p : x∈ids) (b : c<T) :
    Path (build ids w T) H (mid T x) c n ↔ ∃ m, H x c m ∧ n=m+1 := by
  rw [viaMid g p]
  unfold arm mid
  rw [or_iff_right (by omega),or_iff_right (by omega),or_iff_right (by omega)]

theorem oldTop (g : Bound (visible ids) H T) (p : x∈w) (b : c<T) :
    Path (build ids w T) H (top T x) c n ↔ ∃ m, avoid ids H x c m ∧ n=m+2 := by
  rw [viaTop g p,or_iff_right (by unfold top;omega)]
  constructor
  · rintro ⟨y,v,d,k,z,rfl⟩
    obtain ⟨m,t,rfl⟩ := (oldMid g v b).mp z
    exact ⟨_,⟨_,v,d,t⟩,rfl⟩
  rintro ⟨m,⟨y,v,d,t⟩,rfl⟩
  exact ⟨_,v,d,m+1,(oldMid g v b).mpr ⟨_,t,rfl⟩,rfl⟩

#print axioms oldTop
end ForkDual
end Envelope

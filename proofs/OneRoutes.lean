import OneBuild
namespace Envelope
namespace ForkOne
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

theorem root (g : Bound (visible ids) H T) :
    Path (build ids w T) H T c n ↔ c=T ∧ n=0 := by
  rw [branch (sep g late) (parts.mpr (.inl rfl))]
  simp [build]

theorem arm (g : Bound (visible ids) H T) (p : T<x) (t : x≤T+2) :
    Path (build ids w T) H x c n ↔ (c=x ∧ n=0) ∨ (c=T ∧ n=1) := by
  rw [branch (sep g late) (parts.mpr (by omega))]
  have a : (build ids w T).parents x=[T] := by simp [build,show x≠T by omega,t]
  rw [a]
  simp only [List.mem_singleton,exists_eq_left,root g]
  grind

theorem hub (g : Bound (visible ids) H T) :
    Path (build ids w T) H (T+3) c n ↔
      (c=T+3 ∧ n=0) ∨ ∃ y∈ids, ∃ m, H y c m ∧ n=m+1 := by
  rw [branch (sep g late) (parts.mpr (by omega))]
  have e : (build ids w T).parents (T+3)=ids := by simp [build]
  rw [e]
  exact or_congr_right (exists_congr fun _ =>
    and_congr_right fun v => exists_congr fun _ => and_congr (fromOld (sep g late) v) Iff.rfl)

#print axioms hub
end ForkOne
end Envelope

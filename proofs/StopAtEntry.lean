import DiagnoseHistory
namespace Envelope
namespace Duel
open Winners Copies
variable {H G : Row} {I : Nat → Prop} {w ids left right : Word} {T U : Table}
  {B i j x y c n : Nat}

open Leaves Prune
variable {E : Extension}

/-- Alternatively allow a path starting fresh to stop at its first visible
    entry, even in the absence of an old length-zero row there. -/
def Literal (I : Nat → Prop) (E : Extension) (H : Row) : Row :=
  fun x c n => Path E H x c n ∨ E.fresh x ∧ Entry I E x c n

theorem lastVisible (e : Entry I E x c n) : I c := by
  induction e with
  | stop h => exact h
  | step _ _ _ ih => exact ih

theorem coincidence (d : ∀ x, I x → H x x 0) : Literal I E H = Path E H := by
  funext x c n
  apply propext
  constructor
  · rintro (p|⟨_,e⟩)
    · exact p
    exact glue e (d _ (lastVisible e))
  exact Or.inl

theorem endpoint (ix : I x) : Literal I (bud B x) H B x 1 := by
  have f : (bud B x).fresh B := by simp [bud,grow]
  exact .inr ⟨f,.step f (by simp [bud,grow]) (.stop ix)⟩

theorem exactEndpoint (r : Bound I H B) :
    (∀ E, Legal I E → Separate I H E → Literal I E H = Path E H) ↔
      ∀ x, I x → H x x 0 := by
  constructor
  · intro eq x ix
    have p := endpoint (H:=H) (B:=B) ix
    rw [eq (bud B x) (legalGrow (baseRoom I B) (by simp [Over,Vis,ix]))
      (sep r (lateGrow (baseRoom I B))),stepBud r ix] at p
    rcases p with h|⟨m,a,e⟩
    · omega
    exact (show m=0 by omega) ▸ a
  exact fun d _ _ _ => coincidence d

theorem newRow (r : Bound I H B) (ix : I x) :
    Literal I (bud B x) H B c n ↔
      (c=B ∧ n=0) ∨ (c=x ∧ n=1) ∨ ∃ m, H x c m ∧ n=m+1 := by
  rw [Literal,stepBud r ix]
  constructor
  · rintro ((a|b)|⟨_,e⟩)
    · exact .inl a
    · exact .inr (.inr b)
    cases e with
    | stop t => have := r.visible _ t;omega
    | @step _ y _ _ _ m e =>
      have eq : y=x := by simpa [bud,grow] using m
      subst y
      cases e with
      | stop => exact .inr (.inl ⟨rfl,rfl⟩)
      | step f => exact False.elim ((sep r (lateGrow (baseRoom I B))).1 _ ix f)
  rintro (a|⟨rfl,rfl⟩|b)
  · exact .inl (.inl a)
  · have f : (bud B c).fresh B := by simp [bud,grow]
    exact .inr ⟨f,.step f (by simp [bud,grow]) (.stop ix)⟩
  exact .inl (.inr b)

#print axioms exactEndpoint
#print axioms newRow
end Duel
end Envelope

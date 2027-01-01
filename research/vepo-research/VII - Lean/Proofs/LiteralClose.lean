import StrictEndpoint
namespace Envelope
namespace LiteralTest
open Duel Leaves
variable {I : Nat → Prop} {E : Extension} {H G : Row} {B s a x c n : Nat} {w : Word}

def closed (I : Nat → Prop) (H : Row) : Row :=
  fun x c n => H x c n ∨ (I x ∧ c=x ∧ n=0)

def Equivalent (I : Nat → Prop) (H G : Row) :=
  ∀ E, Legal I E → Separate I H E → Separate I G E →
    ∀ w, Over (Vis I E) w → Same (Literal I E H) (Literal I E G) w

theorem bound (h : Bound I H B) : Bound I (closed I H) B := by
  refine ⟨h.visible,?_⟩
  rintro i d k (t|⟨m,rfl,rfl⟩)
  · exact h.row _ _ _ t
  exact ⟨m,h.visible _ m⟩

theorem separated (h : Separate I H E) : Separate I (closed I H) E := by
  refine ⟨h.1,?_⟩
  rintro i d k (t|⟨m,rfl,rfl⟩)
  · exact h.2 _ _ _ t
  exact ⟨m,h.1 _ m⟩

theorem original (h : Separate I H E) (i : I x) : Literal I E H x c n ↔ H x c n := by
  rw [Literal,fromOld h i]
  exact ⟨fun z => z.elim id (fun u => False.elim (h.1 x i u.1)),Or.inl⟩

theorem expand (e : Path E (closed I H) x c n) :
    Path E H x c n ∨ Entry I E x c n := by
  induction e with
  | old t =>
    rcases t with u|⟨i,rfl,rfl⟩
    · exact Or.inl (.old u)
    exact Or.inr (.stop i)
  | self f => exact Or.inl (.self f)
  | step f m _ ih =>
    exact ih.imp (fun u => .step f m u) (fun u => .step f m u)

theorem lift (e : Literal I E H x c n) : Path E (closed I H) x c n := by
  rcases e with p|⟨_,q⟩
  · induction p with
    | old t => exact .old (Or.inl t)
    | self f => exact .self f
    | step f m _ ih => exact .step f m ih
  exact glue (H:=closed I H) q (Or.inr ⟨lastVisible q,rfl,rfl⟩)

theorem fresh (f : E.fresh x) : Literal I E H x c n ↔ Path E (closed I H) x c n :=
  ⟨lift,fun p => (expand p).imp id (fun q => ⟨f,q⟩)⟩

theorem sum (o : Over E.fresh w) :
    Sum (Literal I E H) w c n ↔ Sum (Path E (closed I H)) w c n := by
  induction w generalizing n with
  | nil => rfl
  | cons x xs ih =>
    have u := o x (by simp)
    have v : Over E.fresh xs := fun _ m => o _ (by simp [m])
    simp only [Sum,fresh u,ih v]

theorem picks (o : Over E.fresh w) :
    Picks (Literal I E H) w c ↔ Picks (Path E (closed I H)) w c := by
  simp only [Picks,Best,sum o]

#print axioms picks
end LiteralTest
end Envelope

import MenuSufficient
namespace Envelope
namespace LiteralTest
namespace Menus
open Duel Leaves Prune
variable {I : Nat → Prop} {E F : Extension} {H G : Row} {x c n d m B K : Nat} {w : Word}

def join (E : Extension) (K : Nat) (ps : Word) : Extension where
  fresh x := E.fresh x ∨ x=K
  parents x := if x<K then E.parents x else ps

def keeps (I : Nat → Prop) (B : Nat) (E F : Extension) :=
  ∀ x, Vis I E x → Vis I F x ∧
    ∀ H, Bound I H B → ∀ c n, Path F H x c n ↔ Path E H x c n

theorem trans (p : keeps I B E F) {U} (q : keeps I B F U) : keeps I B E U := by
  intro x m
  obtain ⟨s,a⟩ := p x m
  obtain ⟨t,b⟩ := q x s
  exact ⟨t,fun J h i k => (b J h i k).trans (a J h i k)⟩

theorem addRoom (r : Room I E B K) (o : Over (Vis I E) w) :
    Room I (join E K w) B (K+1) := by
  have small' (x : Nat) (f : (join E K w).fresh x) : x < K+1 :=
    f.elim (fun h => Nat.lt_succ_of_lt (r.space x h)) (fun e => e ▸ Nat.lt_succ_self _)
  refine ⟨⟨⟨_,small'⟩,?_⟩,fun x f => f.elim (r.late x) (fun e => e.symm ▸ r.below),
    Nat.le.step r.below,small'⟩
  obtain ⟨rank,t⟩ := r.legal.2
  obtain ⟨m,p⟩ := ceiling rank K
  refine ⟨fun x => if x<K then rank x else m,?_⟩
  intro x f y a
  rcases f with h|rfl
  · have s := r.space _ h
    have z : y∈E.parents x := by simpa [join,s] using a
    rcases t x h y z with i|⟨i,b⟩
    · exact Or.inl i
    exact Or.inr ⟨Or.inl i,by simpa [r.space y i,s] using b⟩
  · rcases o y (by simpa [join] using a) with i|i
    · exact Or.inl i
    exact Or.inr ⟨Or.inl i,by simpa [r.space y i] using p y (r.space y i)⟩

theorem preserve (r : Room I E B K) : keeps I B E (join E K w) := by
  intro x s
  refine ⟨s.imp_right Or.inl,?_⟩
  intro H h c n
  constructor
  · intro t
    induction t with
    | old a => exact .old a
    | self f => exact .self (f.resolve_right (Nat.ne_of_lt (small r h s)))
    | @step x y c n f a _ ih =>
      have hx := small r h s
      have z := Or.resolve_right f (Nat.ne_of_lt hx)
      have b : y ∈ E.parents x := by simpa [join,hx] using a
      exact .step z b (ih (oldParent r z b))
  · intro t
    induction t with
    | old a => exact .old a
    | self f => exact .self (Or.inl f)
    | step f a _ ih =>
      exact .step (Or.inl f) (by simpa [join,r.space _ f] using a) (ih (oldParent r f a))

theorem next (r : Room I E B K) (o : Over (Vis I E) w) (h : Bound I H B) (l : c<B) :
    Path (join E K w) H K c n ↔ ∃ y∈w, ∃ k, Path E H y c k ∧ n=k+1 := by
  have a := addRoom r o
  rw [branch (sep h a.late) (Or.inr rfl)]
  have t := Nat.ne_of_lt (Nat.lt_of_lt_of_le l r.below)
  simp only [t,false_and,false_or,show (join E K w).parents K=w by simp [join]]
  exact exists_congr fun y => and_congr_right fun m =>
    exists_congr fun k => and_congr_left fun _ => (preserve (w:=w) r y (o y m)).2 _ h c k

end Menus
end LiteralTest
end Envelope

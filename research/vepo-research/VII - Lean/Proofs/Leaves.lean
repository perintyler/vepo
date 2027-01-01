import Unary
import Observer
namespace Envelope
namespace Leaves
open Prune

def Vis (I : Nat → Prop) (E : Extension) (x : Nat) := I x ∨ E.fresh x
def Late (B : Nat) (E : Extension) := ∀ x, E.fresh x → B ≤ x

def grow (E : Extension) (K : Nat) (w : Word) : Extension where
  fresh x := E.fresh x ∨ (K ≤ x ∧ x < K+w.length)
  parents x := if x < K then E.parents x else [(w[x-K]?).getD 0]

def tips (K : Nat) (w : Word) := List.range' K w.length

variable {I : Nat → Prop} {H G : Row} {B K x c n : Nat} {E : Extension} {w : Word}

/-- The fresh interval above the previous graph is private to the query. -/
structure Room (I : Nat → Prop) (E : Extension) (B K : Nat) : Prop where
  legal : Legal I E
  late : Late B E
  below : B ≤ K
  space : ∀ x, E.fresh x → x < K

theorem sep (h : Bound I H B) (l : Late B E) : Separate I H E :=
  ⟨fun i a f => Nat.not_lt_of_ge (l i f) (h.visible i a),fun i c n t =>
    ⟨(h.row i c n t).1,fun f => Nat.not_lt_of_ge (l c f) (h.row i c n t).2⟩⟩

theorem lateGrow (r : Room I E B K) : Late B (grow E K w) := by
  intro x f
  exact f.elim (r.late x) (fun t => Nat.le_trans r.below t.1)

theorem narrowGrow {k} (r : Room I E B K) (h : Narrow E k) (l : 1 ≤ k) :
    Narrow (grow E K w) k := by
  intro x f
  rcases f with a|⟨a,_⟩
  · simpa [grow,r.space x a] using h x a
  · simpa [grow,Nat.not_lt_of_ge a] using l

theorem ceiling (rank : Nat → Nat) (K : Nat) : ∃ m, ∀ x < K, rank x < m := by
  induction K with
  | zero => exact ⟨0,by simp⟩
  | succ K ih =>
    obtain ⟨m,t⟩ := ih
    refine ⟨max m (rank K+1),fun x hx => ?_⟩
    by_cases u : x=K
    · subst x; omega
    have := t x (by omega)
    omega

theorem newParents {i} (h : i < w.length) :
    (grow E K w).parents (K+i) = [w[i]] := by
  simp [grow,Nat.not_lt_of_ge (show K ≤ K+i by omega),List.getElem?_eq_getElem h]

theorem legalGrow (r : Room I E B K) (o : Over (Vis I E) w) :
    Legal I (grow E K w) := by
  obtain ⟨rank,t⟩ := r.legal.2
  obtain ⟨m,u⟩ := ceiling rank K
  refine ⟨⟨K+w.length,fun x f => ?_⟩,fun x => if x < K then rank x else m,?_⟩
  · rcases f with a|a
    · have := r.space x a
      omega
    · exact a.2
  intro x f y a
  rcases f with f|⟨lo,hi⟩
  · have hx := r.space x f
    have z : y ∈ E.parents x := by simpa [grow,hx] using a
    rcases t x f y z with s|⟨s,b⟩
    · exact Or.inl s
    · exact Or.inr ⟨Or.inl s,by simpa [r.space y s,hx] using b⟩
  · obtain ⟨i,l,rfl⟩ : ∃ i, i < w.length ∧ x=K+i := ⟨x-K,by omega,by omega⟩
    rw [newParents l,List.mem_singleton] at a
    subst y
    rcases o _ (List.getElem_mem l) with s|s
    · exact Or.inl s
    · have hy := r.space _ s
      exact Or.inr ⟨Or.inl s,by simpa [hy,show ¬ K+i < K by omega] using u _ hy⟩

theorem oldParent {y} (r : Room I E B K) (f : E.fresh x) (a : y ∈ E.parents x) :
    Vis I E y := by
  obtain ⟨_,t⟩ := r.legal.2
  exact (t x f y a).imp_right And.left

theorem small (r : Room I E B K) (h : Bound I H B) (s : Vis I E x) : x < K :=
  s.elim (fun a => Nat.lt_of_lt_of_le (h.visible _ a) r.below) (r.space x)

theorem limit (r : Room I E B K) (h : Bound I H B) (t : Path E H x c n) : c < K := by
  induction t with
  | old a => exact Nat.lt_of_lt_of_le (h.row _ _ _ a).2 r.below
  | self f => exact r.space _ f
  | step _ _ _ ih => exact ih

theorem stay (r : Room I E B K) (h : Bound I H B) (s : Vis I E x) :
    Path (grow E K w) H x c n ↔ Path E H x c n := by
  constructor
  · intro t
    induction t with
    | old a => exact .old a
    | @self x f => exact .self (f.resolve_right (fun e => Nat.not_le_of_gt (small r h s) e.1))
    | @step x y c n f a _ ih =>
      have hx := small r h s
      have z := Or.resolve_right f (fun e => Nat.not_le_of_gt hx e.1)
      have b : y ∈ E.parents x := by simpa [grow,hx] using a
      exact .step z b (ih (oldParent r z b))
  · intro t
    induction t with
    | old a => exact .old a
    | self f => exact .self (Or.inl f)
    | step f a _ ih =>
      exact .step (Or.inl f) (by simpa [grow,r.space _ f] using a) (ih (oldParent r f a))

theorem tipPath (r : Room I E B K) (h : Bound I H B) (o : Over (Vis I E) w)
    {i} (l : i < w.length) :
    Path (grow E K w) H (K+i) c n ↔
      (c=K+i ∧ n=0) ∨ ∃ t, Path E H w[i] c t ∧ n=t+1 := by
  rw [branch (sep h (lateGrow r)) (Or.inr (by omega)),newParents l]
  simp only [List.mem_singleton,exists_eq_left,stay r h (o _ (List.getElem_mem l))]

end Leaves
end Envelope

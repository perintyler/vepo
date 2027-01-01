import CutLinear
namespace Multilinear
namespace Cut
open Staircase Shared.Profiles.Linear
variable {p q n k d : Nat} {x y s t : Word} {f g : Signal} {fs : List Signal}

abbrev Mat := Matrix Word Word

def approx (p : Nat) (fs : List Signal) (f : Signal) :=
  ∃ g, Span fs g ∧ ∀ x, x.length=p → g x=f x

theorem plus (h : approx p fs f) (v : approx p fs g) : approx p fs (fun x => f x+g x) := by
  obtain ⟨u,s,a⟩ := h
  obtain ⟨w,t,b⟩ := v
  exact ⟨_,.add s t,fun x m => by rw [a _ m,b _ m]⟩

theorem minus (h : approx p fs f) (v : approx p fs g) : approx p fs (fun x => f x-g x) := by
  obtain ⟨u,s,a⟩ := h
  obtain ⟨w,t,b⟩ := v
  refine ⟨_,.add s (.scale (-1) t),?_⟩
  intro x m
  rw [a _ m,b _ m]
  grind

theorem coeffCols (M : Mat) (s : Word)
    (h : ∀ y : Word, y.length=s.length → approx p fs (fun x => M x y)) :
    approx p fs (fun x => coeff (M x) s) := by
  induction s generalizing M with
  | nil => exact h _ rfl
  | cons b s ih =>
    cases b
    · exact ih (fun x => branch (M x) false) (fun y m => h _ (by simp [m]))
    exact ih (fun x => delta (M x)) (fun y m =>
      minus (h (true::y) (by simp [m])) (h (false::y) (by simp [m])))

theorem evalCols (M : Mat) (s : Word)
    (h : ∀ y : Word, y.length=s.length → approx p fs (fun x => M x y)) :
    approx p fs (fun x => evaluate (M x) s) := by
  induction s generalizing M with
  | nil => exact h _ rfl
  | cons b s ih =>
    have a := ih (fun x => branch (M x) false) (fun y m => h _ (by simp [m]))
    cases b
    · exact a
    exact plus a (ih (fun x => branch (M x) true) (fun y m => h _ (by simp [m])))

theorem evalAgree (x : Word) (h : ∀ s, s.length=x.length → f s=g s) :
    evaluate f x=evaluate g x := by
  induction x generalizing f g with
  | nil => exact h _ rfl
  | cons b x ih =>
    have z (r) : evaluate (branch f r) x=evaluate (branch g r) x :=
      ih (fun s p => h _ (by simp [p]))
    cases b
    · exact z false
    rw [evaluate,evaluate,z,z]

def width (p q : Nat) (f : Signal) (k : Nat) :=
  cost (cube p) (cube q) (table f) k

theorem transform {op : Signal → Signal} (h : linear op)
    (w : ∀ (x : Word) (u v : Signal), (∀ s, s.length=x.length → u s=v s) → op u x=op v x)
    (z : ∀ fs : List Signal, ∀ M : Mat, ∀ s : Word,
      (∀ y : Word, y.length=s.length → approx p fs (fun x => M x y)) →
      approx p fs (fun x => op (M x) s))
    (l : ∀ x y, op f (x++y)=op (fun t => op (fun s => f (s++t)) x) y)
    (r : width p q f k) : width p q (op f) k := by
  obtain ⟨fs,e,g⟩ := r
  refine ⟨fs.map op,by simpa using e,?_⟩
  intro y m
  let A : Mat := fun x t => op (fun s => f (s++t)) x
  have a : ∀ t : Word, t.length=y.length → approx p (fs.map op) (fun x => A x t) := by
    intro t b
    obtain ⟨v,i,d⟩ := g t (member.mpr (b.trans (member.mp m)))
    refine ⟨_,spanMap h i,?_⟩
    intro x s
    exact w x v _ (fun u j => d u (member.mpr (j.trans s)))
  obtain ⟨v,i,d⟩ := z _ _ _ a
  exact ⟨_,i,fun x s => (d _ (member.mp s)).trans (l x y).symm⟩

theorem changeBasis : width p q f k ↔ width p q (coeff f) k := by
  constructor
  · exact transform coeffLinear (fun x _ _ => agree x) (fun _ => coeffCols)
      (coeffSplit f)
  intro h
  have u := transform evalLinear (fun x _ _ => evalAgree x) (fun _ => evalCols)
    (evalSplit _) h
  rwa [show evaluate (coeff f)=f from funext (reconstruct f)] at u

#print axioms changeBasis
end Cut
end Multilinear

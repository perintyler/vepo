import Receipts
namespace Hidden
open Shared Receipts
variable {P K Q : Type}

def Seen (tests : Q → Mask P) (f : Mask P) (x : P) :=
  ∃ q, Clear (tests q) f ∧ tests q x

inductive Link (seen : Mask P) (k l : P → K) : Sum K K → Sum K K → Prop
  | refl {x} : Link seen k l x x
  | edge {p} : seen p → Link seen k l (.inl (k p)) (.inr (l p))
  | sym {a b} : Link seen k l a b → Link seen k l b a
  | chain {a b c} : Link seen k l a b → Link seen k l b c → Link seen k l a c

variable {seen : Mask P} {k l : P → K} {v w : K → Bool} {a b : Sum K K}

def paint (v w : K → Bool) : Sum K K → Bool
  | .inl i => v i
  | .inr i => w i

theorem constant (e : ∀ x, seen x → v (k x) = w (l x)) (p : Link seen k l a b) :
    paint v w a = paint v w b := by
  induction p with
  | refl => rfl
  | edge m => exact e _ m
  | sym _ ih => exact ih.symm
  | chain _ _ i j => exact i.trans j

open Classical in
noncomputable def color (seen : Mask P) (k l : P → K) (a b : Sum K K) :=
  decide (Link seen k l a b)

theorem components {p : P} :
    (∀ v w : K → Bool, (∀ x, seen x → v (k x) = w (l x)) → v (k p) = w (l p)) ↔
    Link seen k l (.inl (k p)) (.inr (l p)) := by
  classical
  refine ⟨fun h => ?_,fun path _ _ e => constant e path⟩
  let a : Sum K K := .inl (k p)
  have eq := h (fun i => color seen k l a (.inl i)) (fun i => color seen k l a (.inr i))
  have f : ∀ x, seen x → color seen k l a (.inl (k x)) = color seen k l a (.inr (l x)) := by
    intro x m
    have t : Link seen k l a (.inl (k x)) ↔ Link seen k l a (.inr (l x)) :=
      ⟨fun u => u.chain (.edge m),fun u => u.chain (.sym (.edge m))⟩
    simp [color,t]
  have r : color seen k l a a = true := by simp [color,Link.refl]
  have d : color seen k l a (.inr (l p)) = true := (eq f).symm.trans r
  exact of_decide_eq_true d

def Robust (R : Family P) (allowed : (P → K) → Prop) (tests : Q → Mask P) :=
  ∀ f k v g l w, R f → allowed k → R g → allowed l →
    (∀ q, read k f v (tests q) = read l g w (tests q)) →
      f=g ∧ ∀ x, ¬ f x → v (k x) = w (l x)

theorem characterize (R : Family P) (allowed : (P → K) → Prop)
    (live : ∃ k, allowed k) (tests : Q → Mask P) :
    Robust R allowed tests ↔ Separate R tests ∧
    ∀ f, R f → ∀ k l, allowed k → allowed l → ∀ x, ¬ f x →
      Link (Seen tests f) k l (.inl (k x)) (.inr (l x)) := by
  have obs (f : Mask P) (k : P → K) (v : K → Bool) (q : Q) :
      read k f v (tests q) = read id f (fun p => v (k p)) (tests q) := rfl
  constructor
  · intro h
    constructor
    · obtain ⟨k,ak⟩ := live
      exact ((fixed R k tests).mp (fun f v g w a b e => h f k v g k w a ak b ak e)).1
    · intro f rf k l ak al x nx
      apply components.mp
      intro v w e
      have r : ∀ q, read k f v (tests q) = read l f w (tests q) := by
        intro q
        rw [obs f k v q,obs f l w q]
        exact reply.mpr ⟨Iff.rfl,fun c y m => e y ⟨q,c,m⟩⟩
      exact (h f k v f l w rf ak rf al r).2 x nx
  · rintro ⟨sep,links⟩ f k v g l w rf ak rg al h
    have e := fun q => reply.mp ((obs f k v q).symm.trans ((h q).trans (obs g l w q)))
    refine ⟨sep f g rf rg (fun q => (e q).1),fun x nx =>
      components.mpr (links f rf k l ak al x nx) v w ?_⟩
    rintro y ⟨q,c,m⟩
    exact (e q).2 c y m

#print axioms components
#print axioms characterize
end Hidden

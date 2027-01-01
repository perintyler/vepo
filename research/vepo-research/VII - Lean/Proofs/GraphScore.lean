import GraphBoth
namespace EndTrim
namespace Layers
namespace Graph
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

def gaps : List Nat → List Nat
  | [] => []
  | i::xs => xs.map (·-i) ++ gaps xs

def endsAt (q : Nat) (xs : List Nat) := 0::(xs++[q])

theorem gapsSize (xs : List Nat) :
    2*(gaps xs).length=xs.length*(xs.length-1) := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    rw [gaps,List.length_append,List.length_map,List.length_cons,Nat.mul_add,ih]
    cases xs <;> simp only [List.length_nil,List.length_cons,Nat.add_sub_cancel] <;> grind

theorem allSize (xs : List Nat) (q : Nat) :
    (gaps (endsAt q xs)).length=pairs xs.length := by
  apply Nat.eq_of_mul_eq_mul_left (show 0<2 by decide)
  rw [gapsSize,pairsLaw,endsAt,List.length_cons,List.length_append]
  rfl

theorem everyGap (P : Nat → Prop) :
    (∀ d∈gaps xs, P d) ↔ xs.Pairwise (fun a b => P (b-a)) := by
  induction xs with
  | nil => simp [gaps]
  | cons i xs ih => rw [gaps,List.forall_mem_append,ih,List.pairwise_cons];simp

noncomputable def points (P : Nat → Prop) (xs : List Nat) :=
  ((gaps xs).filter fun i => decide (P i)).length

noncomputable def score (m g : Nat) (G : Nat → Nat → Prop) (xs : List Nat) :=
  points (allowed m g G) (endsAt (stop m g) xs)

theorem scoreBound (m g : Nat) (G : Nat → Nat → Prop) (xs : List Nat) :
    score m g G xs≤pairs xs.length := by
  rw [← allSize xs (stop m g)]
  exact List.length_filter_le ..

theorem scoreLaw : complete (score m g G) xs ↔ admissible m g G xs := by
  rw [complete,score,points,←allSize xs (stop m g),List.length_filter_eq_length_iff]
  simp only [decide_eq_true_eq,everyGap,endsAt,List.pairwise_cons,List.pairwise_append]
  have e : allowed m g G (stop m g) := Or.inl rfl
  simp [admissible,valid]
  grind

#print axioms scoreLaw
end Graph
end Layers
end EndTrim

import TagMeasure
namespace EndTrim
open scoped Classical
variable {X : Type} {R : X → Nat → Nat → Prop} {x : X} {i j a b : Nat}

variable {d h k n : Nat} {ms ns : List Bool} {w u v : Word}

namespace Tags

variable {p q r f s t : Nat} {l m : Word}

theorem separateFlat {Y : Type} {xs : List X} (f : X → List Y) (h : xs.Nodup)
    (each : ∀ x, (f x).Nodup) (uniq : ∀ x y z, z∈f x → z∈f y → x=y) :
    (xs.flatMap f).Nodup := by
  induction xs with
  | nil => exact List.nodup_nil
  | cons x xs ih =>
    obtain ⟨s,t⟩ := List.nodup_cons.mp h
    rw [List.flatMap_cons,List.nodup_append]
    refine ⟨each x,ih t,?_⟩
    rintro i u j v rfl
    obtain ⟨y,k,b⟩ := List.mem_flatMap.mp v
    exact s ((uniq _ _ _ u b).symm ▸ k)

theorem sizeFlat (xs : List X) (f : X → List Word) (g : X → Int)
    (h : ∀ x, ↑(f x).length=g x) : ↑(xs.flatMap f).length=(xs.map g).sum := by
  induction xs with
  | nil => rfl
  | cons a xs ih => simp only [List.flatMap_cons,List.map_cons,List.sum_cons,
      List.length_append,Int.natCast_add,ih,h]

noncomputable def row (ms : Word) (d p q r : Nat) (v m : Word) :=
  ((allWords (2*p+2*q+4)).filter (fun l =>
    decide (fit (original ms d) v d p q r l m))).map (fun l => l++body v++m)

noncomputable def copies (ms : Word) (d p q r : Nat) (v : Word) :=
  (allWords (2*r+2)).flatMap (row ms d p q r v)

theorem rowMem : w∈row ms d p q r v m ↔
    ∃ l, fit (original ms d) v d p q r l m ∧ l++body v++m=w := by
  simp only [row,List.mem_map,List.mem_filter,decide_eq_true_eq,allLaw]
  constructor
  · rintro ⟨l,⟨_,h⟩,y⟩
    exact ⟨l,h,y⟩
  rintro ⟨l,h,y⟩
  exact ⟨l,⟨(fitSize h).1,h⟩,y⟩

theorem copiesMem : w∈copies ms d p q r v ↔
    ∃ l m, fit (original ms d) v d p q r l m ∧ l++body v++m=w := by
  simp only [copies,List.mem_flatMap,rowMem,allLaw]
  constructor
  · rintro ⟨m,_,l,h,y⟩
    exact ⟨l,m,h,y⟩
  rintro ⟨l,m,h,y⟩
  exact ⟨m,(fitSize h).2,l,h,y⟩

#print axioms copiesMem
end Tags
end EndTrim

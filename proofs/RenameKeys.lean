import MarkerCode
namespace Occupancy
namespace BinaryMenu
open Batch
variable {X Y : Type} [DecidableEq X] [DecidableEq Y] {f : X → Y}
def Embeds (f : X → Y) := ∀ x y, f x=f y ↔ x=y

theorem copies (h : Embeds f) (xs : List X) (x : X) :
    (xs.map f).count (f x)=xs.count x := by
  induction xs with
  | nil => rfl
  | cons y ys ih =>
    rw [List.map_cons,List.count_cons,List.count_cons (l:=ys)]
    simp only [beq_iff_eq,h y x,ih]

omit [DecidableEq X] [DecidableEq Y] in
theorem renamed (h : Embeds f) (xs : List X) :
    Cache.pack id (xs.map f)=(Cache.pack id xs).map f := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    rw [List.map_cons,Cache.pack,Cache.pack.eq_2 id x xs]
    simp only [id_eq,ih]
    have e : f x∈(Cache.pack id xs).map f ↔ x∈Cache.pack id xs := by
      simp [h _ x]
    by_cases a : x∈Cache.pack id xs <;> simp [a] <;> simp only [ih,e,a,not_false_eq_true]

theorem transfer (h : Embeds f) (xs : List X) (b : Nat) :
    occupancy (xs.map f) b=occupancy xs b := by
  rw [inclusion,inclusion,renamed h,List.length_map]
  generalize Cache.pack id xs=ks
  induction ks with
  | nil => rfl
  | cons a ks ih =>
    rw [List.map_cons,add,add,copies h,ih]

theorem limit {xs : List X} {k : Nat} (h : Embeds f) (p : Bounded xs k) :
    Bounded (xs.map f) k := by
  intro y a
  obtain ⟨x,u,rfl⟩ := List.mem_map.mp a
  rw [copies h]
  exact p _ u

#print axioms transfer
end BinaryMenu
end Occupancy

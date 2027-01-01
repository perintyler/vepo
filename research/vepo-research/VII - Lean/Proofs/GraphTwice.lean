import GraphOrdered
namespace EndTrim
namespace Layers
namespace Graph
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

variable {X Y : Type} {as : List X} {bs : List Y}

theorem injMap (f : X → Y) (a : as.Nodup)
    (e : ∀ x∈as, ∀ y∈as, f x=f y → x=y) : (as.map f).Nodup :=
  List.pairwise_map.mpr (a.imp_of_mem (fun i j h p => h (e _ i _ j p)))

theorem twice (f g : X → Y) (a : as.Nodup) (b : bs.Nodup)
    (left : ∀ x∈as, ∀ y∈as, f x=f y → x=y)
    (right : ∀ x∈as, ∀ y∈as, g x=g y → x=y)
    (apart : ∀ x∈as, ∀ y∈as, f x≠g y)
    (onto : ∀ y, y∈bs ↔ ∃ x∈as, f x=y ∨ g x=y) : bs.length=2*as.length := by
  have u : (as.map f++as.map g).Nodup := by
    refine List.nodup_append.mpr ⟨injMap f a left,injMap g a right,?_⟩
    rintro i h j t rfl
    obtain ⟨x,m,rfl⟩ := List.mem_map.mp h
    obtain ⟨y,n,e⟩ := List.mem_map.mp t
    exact apart x m y n e.symm
  have z := cardinal b u (fun y => by rw [onto,List.mem_append,List.mem_map,List.mem_map];grind)
  simpa [Nat.two_mul] using z

#print axioms twice
end Graph
end Layers
end EndTrim

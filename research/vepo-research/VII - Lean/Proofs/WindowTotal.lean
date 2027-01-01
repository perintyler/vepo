import WindowLaw
namespace EndTrim
namespace Layers
namespace Window
open Graph Tags
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

variable {ms w u v : Word} {r s D K P : Nat} {A : Nat → Prop}

theorem mapHits (f : Nat → Nat) :
    hits (xs.map f) A=hits xs (fun x => A (f x)) := by
  induction xs with
  | nil => rfl
  | cons i xs ih => rw [List.map_cons,step,step i,ih]

theorem subCount (h : xs.Sublist ys) (b : ys.Nodup) :
    hits xs A=hits ys A ↔ ∀ i∈ys, A i → i∈xs := by
  constructor
  · intro e
    unfold hits at e
    have y := (h.filter (fun i => decide (A i))).eq_of_length (Int.ofNat_inj.mp e)
    intro i t u
    have v : i∈ys.filter (fun i => decide (A i)) := by simp [t,u]
    rw [←y] at v
    exact (List.mem_filter.mp v).1
  intro t
  unfold hits
  apply congrArg Int.ofNat
  apply cardinal (List.Pairwise.filter _ (b.sublist h)) (List.Pairwise.filter _ b)
  intro i
  simp only [List.mem_filter,decide_eq_true_eq]
  exact ⟨fun z => ⟨h.subset z.1,z.2⟩,fun z => ⟨t i z.1 z.2,z.2⟩⟩

theorem total (ms : Word) :
    hits (List.range ms.length) (fun i => ms[i]?=some false)=markers ms := by
  induction ms with
  | nil => rfl
  | cons b ms ih =>
    rw [List.length_cons,List.range_succ_eq_map,step,mapHits]
    simp only [List.getElem?_cons_succ,ih,List.getElem?_cons_zero]
    cases b <;> simp [markers]

#print axioms total
end Window
end Layers
end EndTrim

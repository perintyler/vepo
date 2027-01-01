import HallAllocate
namespace Occupancy
namespace Hall
open Batch Marginal
open scoped Classical
variable {I X : Type} {is : List I} {xs : List X} {i : I} {x : X}
variable {need : I → Int} {R : I → X → Prop} {s t : I → Prop}

theorem zero {P : I → Prop} (h : ∀ i∈is, ¬P i) :
    add is (fun i => bit (P i))=0 := by
  rw [addExt (g:=fun _ => 0) (by intro i m;simp [bit,h i m]),constant,Int.mul_zero]

theorem once {P : I → Prop} (d : is.Nodup)
    (h : ∀ i∈is, ∀ j∈is, P i → P j → i=j) :
    add is (fun i => bit (P i))≤1 := by
  induction is with
  | nil => rw [add];decide
  | cons i is ih =>
    obtain ⟨e,d⟩ := List.nodup_cons.mp d
    rw [add]
    by_cases t : P i
    · have q : ∀ j∈is, ¬P j := fun j m p => e
        ((h j (List.mem_cons_of_mem _ m) i List.mem_cons_self p t) ▸ m)
      rw [zero q]
      simp [bit,t]
    rw [bit,ite_eq_right t,Int.zero_add]
    exact ih d (fun a b c k => h a (List.mem_cons_of_mem _ b) c (List.mem_cons_of_mem _ k))

theorem unit {P : I → Prop} {A : Prop} (d : is.Nodup)
    (h : ∀ i∈is, ∀ j∈is, P i → P j → i=j)
    (e : ∀ i∈is, P i → A) : add is (fun i => bit (P i))≤bit A := by
  unfold bit
  split
  · exact once d h
  rename_i a
  exact Int.le_of_eq (zero (P:=P) (fun i m p => a (e i m p)))

theorem necessary (d : is.Nodup) (h : served is R need xs) :
    ok is R need xs := by
  obtain ⟨pick,w⟩ := h
  intro s
  apply Int.le_trans (b:=add is (fun i => add xs (fun x => bit (s i ∧ R i x ∧ pick x=some i))))
  · apply weaker
    intro i m
    by_cases t : s i
    · simpa only [t,ite_true,true_and] using w i m
    simp [t,bit,constant]
  rw [exchange]
  apply weaker
  intro x _
  apply unit d
  · exact fun i _ j _ p q => Option.some.inj (p.2.2.symm.trans q.2.2)
  exact fun i m p => ⟨i,m,p.1,p.2.1⟩

theorem hall (d : is.Nodup) (p : xs.Nodup) : served is R need xs ↔ ok is R need xs :=
  ⟨necessary d,allocate d p⟩

#print axioms hall
end Hall
end Occupancy

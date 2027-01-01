import PriceAnswer
namespace Envelope
namespace Pricing
open Copies Cells SignedFace
variable {I : Nat → Prop} {H : Row} {w s u v : Word} {i j n : Nat}

variable {xs : List Seed} {e : Seed} {read : Oracle} {z : Int}

theorem exact (c : Book I H xs) (b : s ≠ []) (x : u ⊆ s) (y : v ⊆ s)
    (a : CorrectOn H read (queries xs s u v)) :
    (j,z) ∈ answer read xs s u v ↔ Face I H s u v j z := by
  rw [answerLaw]
  constructor
  · rintro ⟨⟨e,m,t⟩,h⟩
    have k := costs c x y a m
    simp only [t] at k
    have low (i : Nat) (p : Present I H s i) : z ≤ val H u v i := by
      obtain ⟨f,l,rfl⟩ := included c b p
      exact Int.le_trans (h f l) (costs c x y a l).2.2.1
    exact ⟨k.1,Int.le_antisymm k.2.1 (low j k.1),low⟩
  rintro ⟨p,t,l⟩
  obtain ⟨e,m,rfl⟩ := included c b p
  have h (f : Seed) (z : f ∈ retained xs s) := costs c x y a z
  have y := h e m
  have v1 := l _ y.1
  refine ⟨⟨e,m,Prod.ext ?_ ?_⟩,fun f g => Int.le_trans (l _ (h f g).1) (h f g).2.1⟩
  · exact (y.2.2.2 (t.symm ▸ v1)).symm
  exact Int.le_antisymm (Int.le_trans y.2.2.1 (Int.le_of_eq t)) (Int.le_trans v1 y.2.1)

theorem count (xs s u v) : (queries xs s u v).length = (retained xs s).length :=
  List.length_map _

theorem uniqueJobs (h : (xs.map Seed.label).Nodup) (s : Word) :
    ((retained xs s).map Seed.label).Nodup :=
  h.sublist (List.filter_sublist.map _)

open Winners Guarded
theorem bankLabels (q T ids ts) :
    ((bank q T ids ts).map Seed.label).Sublist ts := by
  suffices aux : ∀ ys : Word, ((ys.filterMap fun i => (sample q T ids ts i).map fun w =>
      Seed.mk i w (total T w i)).map Seed.label).Sublist ys from aux ts
  intro ys
  induction ys with
  | nil => exact .slnil
  | cons i ys ih =>
    cases e : sample q T ids ts i with
    | none => simpa [List.filterMap_cons,e] using ih.cons i
    | some w => simpa [List.filterMap_cons,e] using ih.cons_cons i

theorem uniqueTable (q T ids s) {ts : Word} (n : ts.Nodup) :
    ((retained (bank q T ids ts) s).map Seed.label).Nodup :=
  uniqueJobs (n.sublist (bankLabels ..)) _

#print axioms exact
end Pricing
end Envelope

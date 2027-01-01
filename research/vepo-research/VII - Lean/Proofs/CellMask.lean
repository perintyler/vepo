import CellMinimum
namespace Envelope
namespace Cells
open Copies Winners
variable {H G A : Row} {I : Nat → Prop} {x j n B : Nat} {w : Word}
open Guarded

def Required (I : Nat → Prop) (H : Row) (x j : Nat) :=
  Used I H x j ∨ I x ∧ I j ∧ Reach H x j

def restrict (H : Row) (keep : Nat → Nat → Prop) : Row :=
  fun x i n => H x i n ∧ keep x i

theorem mask (a : Bound I H B) (keep : Nat → Nat → Prop) :
    Substitutable I H (restrict H keep) ↔
      ∀ x j, Required I H x j → keep x j := by
  have b : Bound I (restrict H keep) B := ⟨a.visible,fun _ _ _ h => a.row _ _ _ h.1⟩
  have d : Delay I H (restrict H keep) := fun _ _ _ n t => ⟨n,t.1,Nat.le_refl _⟩
  rw [history a b d]
  constructor
  · rintro ⟨r,f⟩ x j (u|⟨ix,ij,h⟩)
    · exact (f _ _ u).2
    obtain ⟨_,_,e⟩ := (r x j ix ij).mp h
    exact e
  intro t
  refine ⟨fun x i m v => ⟨?_,fun ⟨z,g,_⟩ => ⟨z,g⟩⟩,?_⟩
  · rintro ⟨z,g⟩
    exact ⟨z,g,t _ _ (.inr ⟨m,v,z,g⟩)⟩
  exact fun _ _ u => ⟨(shortest (reached u)).1,t _ _ (.inl u)⟩

def keep (q : Query) (T : Table) (ids targets : Word) (x j : Nat) :=
  (activeInputs q T ids targets j).contains x ||
    (ids.contains x && ids.contains j && (T x j).isSome)

theorem keepLaw {q : Query} {T : Table} {ids targets : Word}
    (c : Correct q) (h : Valid H I T) (l : Listed I H ids targets) :
    keep q T ids targets x j = true ↔ Required I H x j := by
  simp only [keep,Bool.or_eq_true,Bool.and_eq_true,List.contains_iff_mem,
    usedLaw c h l,l.sources,Required,and_assoc]
  by_cases e : I x
  · rw [h.reached _ e]
  simp [e]

theorem least {q : Query} {T : Table} {ids targets : Word}
    (c : Correct q) (h : Valid H I T) (l : Listed I H ids targets) (a : Bound I H B)
    (m : Nat → Nat → Prop) :
    Substitutable I H (restrict H m) ↔
      ∀ x j, keep q T ids targets x j = true → m x j := by
  simp only [mask a,keepLaw c h l]

#print axioms least
end Cells
end Envelope

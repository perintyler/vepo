import EditLaw
namespace Envelope
namespace Edits
open Copies Winners Duel.Data Cells
variable {T U V : Table} {ids ts : Word} {x j : Nat} {k : Nat × Nat} {ds es : List (Nat × Nat)}

def Agree (ids ts : Word) (T U : Table) :=
  ∀ c, InBox ids ts c → get T c = get U c

theorem agreeRows (h : Agree ids ts T U) : row ids ts T = row ids ts U := by
  funext x j n
  by_cases a : x ∈ ids
  · by_cases b : j ∈ ts
    · have e : T x j = U x j := h (x,j) ⟨a,b⟩
      simp [row,Duel.Data.restrict,e]
    simp [row,Duel.Data.restrict,b]
  simp [row,a]

theorem sameAgree (h : Agree ids ts T U) : Same ids ts T U := by
  have y := refl ids ts U
  unfold Same at *
  rw [agreeRows h];exact y

theorem laterSelf (a : Option Nat) : Later a a := fun n h => ⟨_,h,Nat.le_refl n⟩

theorem total (a b : Option Nat) : Later a b ∨ Later b a := by
  cases a <;> cases b <;> simp [Later] <;> omega

def Step (ids ts : Word) (T U : Table) (k : Cell) :=
  Same ids ts T U ∧ InBox ids ts k ∧ get T k ≠ get U k ∧
    ∀ c, InBox ids ts c → c ≠ k → get T c = get U c

theorem flip (a : Step ids ts T U k) : Step ids ts U T k :=
  ⟨symm a.1,a.2.1,Ne.symm a.2.2.1,fun _ m f => (a.2.2.2 _ m f).symm⟩

theorem one (a : Step ids ts T U k) (d : Later (get T k) (get U k)) :
    Stable ids ts T U := by
  refine ((slowLaw ?_).mp a.1).2
  intro c m
  by_cases b : c=k
  · exact b.symm ▸ d
  rw [a.2.2.2 _ m b]
  exact laterSelf _

theorem frozen (a : Step ids ts T U k) : Stable ids ts T U := by
  rcases total (get T k) (get U k) with d|d
  · exact one a d
  exact fun _ m => (one (flip a) d _ ((marked a.1).mp m)).symm

inductive Walk (ids ts : Word) : Table → Table → List Cell → Prop where
  | done {T U : Table} : Agree ids ts T U → Walk ids ts T U []
  | next {T U V : Table} {c : Cell} {ds : List Cell} :
    Step ids ts T U c → Walk ids ts U V ds → Walk ids ts T V (c::ds)

theorem joins (a : Walk ids ts T U ds) (b : Walk ids ts U V es) :
    Walk ids ts T V (ds++es) := by
  induction a with
  | done h =>
    cases b with
    | done e => exact .done (fun c m => (h c m).trans (e c m))
    | next t w =>
      exact .next ⟨trans (sameAgree h) t.1,t.2.1,by rw [h _ t.2.1];exact t.2.2.1,
        fun c m f => (h c m).trans (t.2.2.2 c m f)⟩ w
  | next t _ ih => exact .next t (ih b)

theorem backward (a : Walk ids ts T U ds) : Walk ids ts U T ds.reverse := by
  induction a with
  | done h => exact .done (fun _ m => (h _ m).symm)
  | next t _ ih =>
    rw [List.reverse_cons]
    exact joins ih (.next (flip t) (.done (fun _ _ => rfl)))

theorem locked (a : Walk ids ts T U ds) : Same ids ts T U ∧ Stable ids ts T U := by
  induction a with
  | done h => exact ⟨sameAgree h,fun _ m => h _ (value m).1⟩
  | next t _ ih =>
    exact ⟨trans t.1 ih.1,fun _ m => (frozen t _ m).trans (ih.2 _ ((marked t.1).mp m))⟩

theorem untouched (a : Walk ids ts T U ds) (m : InBox ids ts k) (v : k ∉ ds) :
    get T k = get U k := by
  induction a with
  | done h => exact h _ m
  | next t _ ih =>
    simp only [List.mem_cons,not_or] at v
    exact (t.2.2.2 k m v.1).trans (ih v.2)

#print axioms locked
end Edits
end Envelope

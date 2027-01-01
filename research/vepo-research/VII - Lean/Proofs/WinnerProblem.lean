import WinnerRules
namespace Envelope
namespace Winners
open Counts Copies Residual
variable {xs ys u v w : Word} {x i j B : Nat} {I : Nat → Prop} {H : Row}
variable {T : Table} {ids targets : Word}

def enough : Rule Nat := ⟨fun _ => 1,2⟩

def problem (T : Table) (targets u : Word) (i : Nat) : Formula Nat :=
  [enough] :: (u.map (fun x => [includeID x]) ++
    targets.map (fun j => [miss T j, beat T i j]))

def listed (H : Row) (targets : Word) (w : Word) :=
  ∀ j, Common H w j → j ∈ targets

theorem size : Holds xs ys enough ↔ 2 ≤ (expand xs ys).length := by
  have eq (w : Word) : (w.map enough.coeff).sum = (w.length : Int) := by
    induction w with
    | nil => simp
    | cons x w ih =>
      rw [List.map_cons,List.sum_cons,ih,List.length_cons,Int.natCast_add]
      change 1 + _ = _ + _
      omega
  unfold Holds
  rw [dotExpand,eq]
  simp [enough]
  omega

theorem parts :
    Models xs ys (problem T targets u i) ↔
      2 ≤ (expand xs ys).length ∧ u ⊆ expand xs ys ∧
      ∀ j ∈ targets, Holds xs ys (miss T j) ∨ Holds xs ys (beat T i j) := by
  simp [Models,problem,List.subset_def,or_imp,forall_and,size,includeLaw]

theorem problemLaw (h : Valid H I T) (o : Over I (expand xs ys))
    (f : Common H (expand xs ys) i)
    (r : 2 ≤ (expand xs ys).length → listed H targets (expand xs ys)) :
    Models xs ys (problem T targets u i) ↔ u ⊆ expand xs ys ∧ Picks H (expand xs ys) i := by
  rw [parts]
  constructor
  · rintro ⟨l,m,g⟩
    refine ⟨m,(pick l).mpr ⟨f,fun j a => ?_⟩⟩
    rcases g j (r l j a) with t|t
    · exact False.elim ((missLaw h o).mp t a)
    exact (beatLaw h o f a).mp t
  rintro ⟨m,p⟩
  refine ⟨p.1,m,fun j _ => ?_⟩
  by_cases a : Common H (expand xs ys) j
  · exact .inr ((beatLaw h o f a).mpr (((pick p.1).mp p).2 j a))
  exact .inl ((missLaw h o).mpr a)

#print axioms problemLaw
end Winners
end Envelope

import CellDelay
import GuardedHistory
namespace Envelope
namespace Cells
open Copies Winners
variable {H G A : Row} {I : Nat → Prop} {x j n B : Nat} {w : Word}
open Guarded
variable {ids targets : Word} {T : Table} {q : Query}

def UsesAll (I : Nat → Prop) (H : Row) (j : Nat) (w : Word) :=
  Over I w ∧ Picks H w j ∧ ∀ x, Used I H x j → x ∈ w

def activeInputs (q : Query) (T : Table) (ids targets : Word) (j : Nat) :=
  Guarded.greatest q (rules T targets [] j) (choices T ids j)

theorem admissible (h : Valid H I T) (l : Listed I H ids targets) :
    Over I w ∧ Picks H w j ↔
    w ⊆ choices T ids j ∧ Admits (rules T targets [] j) w := by
  have b (s : w ⊆ choices T ids j) :
      Picks H w j ↔ Admits (rules T targets [] j) w := by
    obtain ⟨ys,e⟩ := encode s
    obtain ⟨o,f⟩ := selected h l (sub (xs:=choices T ids j) (ys:=ys))
    have a := problemLaw (u:=[]) h o f (l.covers _ o)
    simp only [List.nil_subset,true_and,MaxKey.permPick e] at a
    exact a.symm.trans (link.symm.trans ⟨reorder _ e,reorder _ e.symm⟩)
  constructor
  · rintro ⟨o,t⟩
    have s : w ⊆ choices T ids j := by
      intro x m
      exact List.mem_filter.mpr ⟨(l.sources x).mpr (o x m),
        (h.reached _ (o x m) _).mpr (((pick t.1).mp t).1 x m)⟩
    exact ⟨s,(b s).mp t⟩
  rintro ⟨s,t⟩
  exact ⟨(selected h l s).1,(b s).mpr t⟩

theorem inside (c : Correct q) (h : Valid H I T) (l : Listed I H ids targets)
    (u : Used I H x j) : x ∈ activeInputs q T ids targets j := by
  obtain ⟨w,o,m,p⟩ := u
  obtain ⟨a,g⟩ := (admissible h l).mp ⟨o,p⟩
  exact survivesAll c g a m

theorem attainInputs (c : Correct q) (h : Valid H I T) (l : Listed I H ids targets)
    (z : activeInputs q T ids targets j ≠ []) :
    ∃ w, UsesAll I H j w ∧ activeInputs q T ids targets j ⊆ w := by
  obtain ⟨v,t,g,y,_⟩ := attainAll c rfl z
  obtain ⟨o,p⟩ := (admissible h l).mpr ⟨t.trans (Support.inside ..).subset,y⟩
  exact ⟨v,⟨o,p,fun _ u => g (inside c h l u)⟩,g⟩

theorem usedLaw (c : Correct q) (h : Valid H I T) (l : Listed I H ids targets) :
    x ∈ activeInputs q T ids targets j ↔ Used I H x j := by
  refine ⟨fun m => ?_,inside c h l⟩
  obtain ⟨w,⟨o,t,_⟩,g⟩ := attainInputs c h l (List.ne_nil_of_mem m)
  exact ⟨w,o,g m,t⟩

#print axioms attainInputs
#print axioms usedLaw
end Cells
end Envelope

import CellCover
namespace Envelope
namespace Cells
open Copies Winners
variable {H G A : Row} {I : Nat → Prop} {x j n B : Nat} {w : Word}
open Guarded Duel
variable {ids targets : Word} {T : Table} {q : Query}

def sample (q : Query) (T : Table) (ids targets : Word) (j : Nat) :=
  findWord T ids targets (activeInputs q T ids targets j) j

theorem returned (c : Correct q) (h : Valid H I T) (l : Listed I H ids targets)
    (e : sample q T ids targets j = some w) : UsesAll I H j w := by
  obtain ⟨o,u,t⟩ := Winners.correct h l e
  exact ⟨o,t,fun _ f => u (inside c h l f)⟩

theorem existsSample (c : Correct q) (h : Valid H I T) (l : Listed I H ids targets)
    (a : Used I H x j) : ∃ w, sample q T ids targets j = some w := by
  obtain ⟨w,⟨o,t,_⟩,f⟩ := attainInputs c h l (List.ne_nil_of_mem (inside c h l a))
  have y := ((admissible h l).mp ⟨o,t⟩).1
  obtain ⟨zs,p⟩ := encode y
  obtain ⟨g,b⟩ := selected h l (sub (xs:=choices T ids j) (ys:=zs))
  have ok := (problemLaw (u:=activeInputs q T ids targets j)
    h g b (l.covers _ g)).mpr ⟨fun _ v => p.mem_iff.mpr (f v),(MaxKey.permPick p).mpr t⟩
  unfold sample findWord
  simp only
  cases e : Counts.search (choices T ids j) (problem T targets (activeInputs q T ids targets j) j) with
  | none => exact False.elim (Counts.missing.mp e zs ok)
  | some zs => exact ⟨_,rfl⟩

theorem witness (a : Bound I H B) (b : Bound I G B) (d : Delay I H G)
    (h : Valid H I T) (u : UsesAll I H j w) (m : Used I H x j)
    (e : ¬G x j (dist H x j)) : Distinguishes I B H G (build T j w) := by
  obtain ⟨o,t,g⟩ := u
  have y := Residual.rawCost t
  apply exhibit h a b o
  refine ⟨t.1,_,strict.mpr ⟨y,fun i n s f => ?_⟩⟩
  obtain ⟨r,p,k⟩ := delayed d o s
  have v := y.2 _ _ r
  unfold Before at f v
  obtain rfl : i=j := by omega
  exact e (k (by omega) x (g x m))

def suite (q : Query) (T : Table) (ids targets : Word) : List Example :=
  targets.filterMap fun j => (sample q T ids targets j).map (build T j)

theorem complete (c : Correct q) (h : Valid H I T) (l : Listed I H ids targets)
    (a : Bound I H B) (b : Bound I G B) (d : Delay I H G)
    (z : ¬Fixed I H G) : ∃ e ∈ suite q T ids targets, Distinguishes I B H G e := by
  apply Classical.byContradiction
  intro no
  apply z
  intro x j u
  apply Classical.byContradiction
  intro g
  obtain ⟨w,e⟩ := existsSample c h l u
  obtain ⟨o,t,v⟩ := returned c h l e
  have m := l.covers _ o t.1 _ (((pick t.1).mp t).1)
  exact no ⟨_,List.mem_filterMap.mpr ⟨j,m,by rw [e];rfl⟩,witness a b d h ⟨o,t,v⟩ u g⟩

#print axioms complete
end Cells
end Envelope

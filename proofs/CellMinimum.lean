import CellRaise
namespace Envelope
namespace Cells
open Copies Winners
variable {H G A : Row} {I : Nat → Prop} {x j n B : Nat} {w : Word}
open Guarded Duel
variable {ids targets : Word} {T : Table} {q : Query}

structure Check where
  extension : Extension
  request : Word
  label : Nat

def Pass (H : Row) (t : Check) :=
  Picks (Path t.extension H) t.request t.label

def Complete (I : Nat → Prop) (B : Nat) (H : Row) (cs : List Check) :=
  (∀ t ∈ cs, Pass H t) ∧
    ∀ G, Bound I G B → Delay I H G → Leaves.ReachEq I H G →
      (∀ t ∈ cs, Pass G t) → Substitutable I H G

def checks (I : Nat → Prop) (B : Nat) (q : Query) (T : Table) (ids targets : Word) :=
  (suite q T ids targets).map (fun e => (⟨tree I B e,query B e,e.label⟩ : Check))

theorem ready (c : Correct q) (h : Valid H I T) (l : Listed I H ids targets)
    (a : Bound I H B) : Complete I B H (checks I B q T ids targets) := by
  constructor
  · intro t m
    obtain ⟨e,g,rfl⟩ := List.mem_map.mp m
    exact (calibrated c h l a a g).2.2.2.2.2
  intro G b d r v
  exact (tests c h l a b d).mpr ⟨r,fun e g => v _ (List.mem_map.mpr ⟨e,g,rfl⟩)⟩

theorem must (a : Bound I H B) {cs : List Check} (f : Complete I B H cs)
    (u : Used I H x j) : j ∈ cs.map Check.label := by
  apply Classical.byContradiction
  intro no
  apply breaks a u
  apply f.2 _ (raiseBound a) raiseDelay raiseReach
  intro t m
  exact unaffected (f.1 t m) (fun e => no (List.mem_map.mpr ⟨t,m,e⟩))

theorem labels (q : Query) (T : Table) (ids targets : Word) (I : Nat → Prop) (B : Nat) :
    ((checks I B q T ids targets).map Check.label).Sublist targets := by
  suffices r : ∀ ts : Word, ((ts.filterMap (fun j =>
      (sample q T ids targets j).map (build T j))).map Example.label).Sublist ts by
    simpa only [checks,suite,List.map_map,Function.comp_def] using r targets
  intro ts
  induction ts with
  | nil => exact .slnil
  | cons j ts ih =>
    cases e : sample q T ids targets j with
    | none => simpa [List.filterMap_cons,e] using ih.cons j
    | some w => simpa [List.filterMap_cons,e,build] using ih.cons_cons j

theorem supported (c : Correct q) (h : Valid H I T) (l : Listed I H ids targets)
    (m : j ∈ (checks I B q T ids targets).map Check.label) :
    ∃ x, Used I H x j := by
  obtain ⟨t,g,rfl⟩ := List.mem_map.mp m
  obtain ⟨e,u,rfl⟩ := List.mem_map.mp g
  obtain ⟨i,_,z⟩ := List.mem_filterMap.mp u
  obtain ⟨w,e,rfl⟩ := Option.map_eq_some_iff.mp z
  obtain ⟨o,f,_⟩ := returned c h l e
  obtain ⟨x,r⟩ := List.exists_mem_of_ne_nil w (by intro t;subst w;simp [Picks] at f)
  exact ⟨x,w,o,r,f⟩

theorem minimum (c : Correct q) (h : Valid H I T) (l : Listed I H ids targets)
    (a : Bound I H B) (n : targets.Nodup) {cs : List Check} (f : Complete I B H cs) :
    (checks I B q T ids targets).length ≤ cs.length := by
  have p := (labels q T ids targets I B).nodup n
  have z : (checks I B q T ids targets).map Check.label ⊆ cs.map Check.label := by
    intro j m
    obtain ⟨x,g⟩ := supported c h l m
    exact must a f g
  simpa using p.length_le_of_subset z

#print axioms ready
#print axioms minimum
end Cells
end Envelope

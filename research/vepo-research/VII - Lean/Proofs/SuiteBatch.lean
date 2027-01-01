import SuiteProbe
namespace Envelope
namespace Conformance
open AuditWalk Interval Copies Residual
variable {lo mid hi : Edges} {H G : Row} {I : Nat → Prop} {B x c n T : Nat} {ids w : Word} {f : Book}

def pieces (ids : Word) (f : Book) (c : Nat) :=
  ids.filterMap fun x => Winners.findWord (table f) ids (targets ids f) [x] c

def batch (ids : Word) (f : Book) (c : Nat) := (pieces ids f c).flatten

theorem flattenWins {ws : List Word} (v : ∀ w ∈ ws, Over I w ∧ Picks G w c)
    (d : ws ≠ []) : Over I ws.flatten ∧ Picks G ws.flatten c := by
  induction ws with
  | nil => contradiction
  | cons w ws ih =>
    obtain ⟨o,p⟩ := v w List.mem_cons_self
    by_cases e : ws=[]
    · simpa [e] using And.intro o p
    obtain ⟨t,q⟩ := ih (fun _ m => v _ (List.mem_cons_of_mem _ m)) e
    exact ⟨fun i m => (List.mem_append.mp m).elim (o i) (t i),both p q⟩

theorem batchWins (h : Checked hi ids f) (d : batch ids f c ≠ []) :
    Over (visible ids) (batch ids f c) ∧ Picks (expose ids hi) (batch ids f c) c := by
  apply flattenWins
  · intro w m
    obtain ⟨_,_,t⟩ := List.mem_filterMap.mp m
    obtain ⟨o,_,p⟩ := Winners.correct (valid h) (listedGraph h) t
    exact ⟨o,p⟩
  intro e
  simp [batch,e] at d

theorem batchLaw (h : Checked hi ids f) :
    x ∈ batch ids f c ↔ x∈ids ∧ Live (expose ids hi) (visible ids) [x] c := by
  constructor
  · intro m
    obtain ⟨o,p⟩ := batchWins h (c:=c) (by intro e;rw [e] at m;contradiction)
    exact ⟨o x m,reserve o p (by simpa)⟩
  rintro ⟨i,l⟩
  obtain ⟨w,u⟩ := Winners.existsWord (valid h) (listedGraph h)
    (show Over (visible ids) [x] by simpa [Over,visible]) l
  exact List.mem_flatten.mpr ⟨w,List.mem_filterMap.mpr ⟨x,i,u⟩,
    (Winners.correct (valid h) (listedGraph h) u).2.1 List.mem_cons_self⟩

#print axioms batchWins
#print axioms batchLaw
end Conformance
end Envelope

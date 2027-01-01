import RangeCells
namespace Envelope
namespace Interval
open AuditWalk
variable {lo mid hi : Edges} {D : Labels} {x y z a b c n m k : Nat} {ids w : Word}

open Winners Copies Residual
variable {f : Book}

def wave (es : Edges) (x : Nat) : Nat → Word
  | 0 => [x]
  | k+1 => let last := wave es x k
           (es.filterMap (fun e => if e.1∈last then some e.2 else none)).eraseDups

theorem waveLaw : y∈wave lo x n ↔ Walk lo x y n := by
  induction n generalizing y with
  | zero =>
    simp only [wave,List.mem_singleton]
    exact ⟨fun e => e.symm ▸ Walk.start,fun h => by cases h;rfl⟩
  | succ n ih =>
    rw [wave,List.mem_eraseDups,List.mem_filterMap]
    constructor
    · rintro ⟨⟨i,j⟩,e,t⟩
      simp only at t
      split at t
      · rename_i v
        cases t
        exact .step (ih.mp v) e
      contradiction
    intro t
    cases t with
    | @step i j m p e =>
      exact ⟨(i,y),e,by simp [ih.mpr p]⟩

def testCell (lo : Edges) (ids : Word) (f : Book) (x c : Nat) :=
  !can (table f) ids (targets ids f) [x] c ||
    (labels (f x) c).any fun n => decide (c∈wave lo x n)

theorem used (b : Checked hi ids f) (ix : x∈ids)
    (u : Live (expose ids hi) (visible ids) [x] c) :
    c∈targets ids f ∧ labels (f x) c=some (dist (expose ids hi) x c) := by
  obtain ⟨v,_,p⟩ := u
  have q := common (Classical.choose_spec p.2).1 x List.mem_cons_self
  obtain ⟨k,_,t⟩ := q
  refine ⟨support b ix t,?_⟩
  have e := shortest (show Reach (expose ids hi) x c from ⟨k,ix,t⟩)
  exact ((sound (spec.mp (b x ix)).2) _ _).mpr ⟨e.1.2,fun _ v => e.2 _ ⟨ix,v⟩⟩

theorem testLaw (b : Checked hi ids f) (ix : x∈ids) :
    testCell lo ids f x c=true ↔
      (Live (expose ids hi) (visible ids) [x] c →
        expose ids lo x c (dist (expose ids hi) x c)) := by
  have a := canLaw (i:=c) (valid b) (listedGraph b)
    (show Over (visible ids) [x] by simpa [Over,visible])
  by_cases v : Live (expose ids hi) (visible ids) [x] c
  · simp [testCell,a.mpr v,(used b ix v).2,v,expose,ix,waveLaw]
  have z := Bool.eq_false_iff.mpr (fun t => v (a.mp t))
  simp [testCell,z,v]

#print axioms testLaw
end Interval
end Envelope

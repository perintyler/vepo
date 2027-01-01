import SuiteBatch
namespace Envelope
namespace Conformance
open AuditWalk Interval Copies Residual
variable {lo mid hi : Edges} {H G : Row} {I : Nat → Prop} {B x c n T : Nat} {ids w : Word} {f : Book}

def makeTest (ids : Word) (f : Book) (c : Nat) : Test :=
  let w := batch ids f c
  ⟨w,c,Winners.total (table f) w c⟩

def winners (ids : Word) (f : Book) :=
  (targets ids f).filter fun c => !(batch ids f c).isEmpty

def suite (ids : Word) (f : Book) := (winners ids f).map (makeTest ids f)

variable {r : Test}

theorem labelsUnique : ((suite ids f).map Test.label).Nodup := by
  have e : Test.label ∘ makeTest ids f = id := rfl
  rw [suite,List.map_map,e,List.map_id]
  exact (Arms.distinct _).filter _

theorem bound : (suite ids f).length ≤ (targets ids f).length := by
  rw [suite,List.length_map]
  exact List.length_filter_le _ _

theorem member (h : Checked hi ids f) (u : r∈suite ids f) :
    Reference (visible ids) (expose ids hi) r ∧
      ∀ x, x∈r.word ↔ x∈ids ∧ Live (expose ids hi) (visible ids) [x] r.label := by
  obtain ⟨c,m,rfl⟩ := List.mem_map.mp u
  obtain ⟨o,p⟩ := batchWins h (c:=c) (by simpa using (List.mem_filter.mp m).2)
  refine ⟨⟨o,p.1,?_⟩,fun _ => batchLaw h⟩
  have l : Live (expose ids hi) (visible ids) (batch ids f c) c :=
    ⟨[],by simp [Over],by simpa using p⟩
  simp only [makeTest,Winners.totalLaw (valid h) o l]
  exact rawCost p

theorem cover (h : Checked hi ids f) (i : x∈ids)
    (l : Live (expose ids hi) (visible ids) [x] c) :
    makeTest ids f c ∈ suite ids f ∧ x ∈ (makeTest ids f c).word := by
  have v := (batchLaw h).mpr ⟨i,l⟩
  have d : batch ids f c ≠ [] := by intro e;rw [e] at v;contradiction
  exact ⟨List.mem_map.mpr ⟨c,List.mem_filter.mpr ⟨(used h i l).1,by simpa⟩,rfl⟩,v⟩

theorem complete (h : Checked hi ids f) (a : lo ⊆ hi) :
    (∀ r ∈ suite ids f, Pass (expose ids lo) r) ↔ Equivalent ids lo hi := by
  rw [←interval a,cellInterval a]
  have inc : Includes (expose ids lo) (expose ids hi) := fun _ _ _ t => ⟨t.1,more a t.2⟩
  constructor
  · intro p x i c l
    obtain ⟨m,v⟩ := cover h i l
    exact (passLaw inc (member h m).1).mp (p _ m) x v
  intro p r m
  obtain ⟨b,t⟩ := member h m
  apply (passLaw inc b).mpr
  intro x i
  obtain ⟨y,v⟩ := (t x).mp i
  exact p x y _ v

#print axioms labelsUnique
#print axioms bound
#print axioms complete
end Conformance
end Envelope

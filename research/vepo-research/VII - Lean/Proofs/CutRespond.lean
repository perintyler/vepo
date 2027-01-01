import CutRequest
namespace CutModel
namespace Residue
open Flow

abbrev Log := List (Pin × Bool)

def read (l : Log) : Request := fun p b => (p,b)∈l

def seed (l : Log) : Seen := fun i => decide (i=src ∨ (i,true)∈l)
def accept (l : Log) (s : Seen) := !s dst && l.all fun t => s t.1 == t.2

def query (es : Edges) (l : Log) : Option (Bits × Bits) :=
  let z := flood (seed l) es
  if accept l z then some (visible z,hidden z) else none

theorem seeded (l : Log) (i : Pin) : seen (seed l) i ↔ Must (read l) i true := by
  simp [seen,seed,Must,src,read]

theorem accepts (g : Net) (l : Log) :
    accept l (flood (seed l) (remainder g))=true ↔ Feasible g (read l) := by
  let es := remainder g
  let z := flood (seed l) es
  rw [criterion]
  simp only [accept,Bool.and_eq_true,Bool.not_eq_true',List.all_eq_true,beq_iff_eq]
  constructor
  · rintro ⟨a,b⟩ p q u v w
    have k : z p=true := (floodLaw ..).1 p ((seeded l p).mpr u)
    have h : z q=true := follow (floodLaw (seed l) es).2.1 w k
    have m : z q=false := by
      rcases v with rfl|t
      · exact a
      exact b (q,false) t
    rw [m] at h
    contradiction
  intro a
  have fit (i : Pin) (b : Bool) (u : Must (read l) i b) : z i=b := by
    cases b with
    | true => exact (floodLaw ..).1 i ((seeded l i).mpr u)
    | false =>
      apply Bool.eq_false_iff.mpr
      intro w
      obtain ⟨p,m,h⟩ := (reached (seed l) es i).mp w
      exact a _ _ ((seeded l p).mp m) u h
  exact ⟨fit _ _ (.inl rfl),fun t h => fit t.1 t.2 (.inr h)⟩

theorem queryLaw (g : Net) (l : Log) :
    (query (remainder g) l).isSome=true ↔ Feasible g (read l) := by
  rw [← accepts,query]
  simp only
  split <;> simp_all

theorem witnessLaw {g : Net} {l : Log} {x h : Bits}
    (a : query (remainder g) l=some (x,h)) : MinimumCut g x h ∧ FitsAll (read l) x h := by
  unfold query at a
  simp only at a
  split at a
  · rename_i b
    cases a
    exact complete (sound ((accepts g l).mp b)) (seeded _)
  contradiction

#print axioms witnessLaw
end Residue
end CutModel

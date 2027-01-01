import CorpusQuestions
namespace Cache
namespace QueryStar
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare Cache.Support Cache.Recode Cache.Numbering Cache.QueryBasis
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

def sequence : Nat → List (Event Nat Unit)
  | 0 => [(.ok 0,false),(.ok 0,true)]
  | n+1 => (.ok (n+1),false)::sequence n

def sample (n : Nat) := [sequence n]

def single : Cap Nat := ⟨1,1,fun _ => 1⟩

theorem feasible (n : Nat) : Plan single [] (sequence n) := by
  have e : Fits single [] := by simp [Fits]
  induction n with
  | zero =>
    exact .step (post:=[0]) True.intro (by simp [Allowed]) (by simp [Fits,single])
      (.step (by simp [Hit]) (by simp [Allowed]) e .stop)
  | succ n ih => exact .step True.intro (by simp [Allowed]) e ih

theorem only (n : Nat) : hits (sample n)=[0] := by
  induction n with
  | zero => rfl
  | succ n ih => exact ih

theorem keys {x n : Nat} : x∈entries (sample n) ↔ x≤n := by
  induction n with
  | zero => simp [sample,sequence,entries,Except.toOption]
  | succ n ih =>
    change x∈(n+1)::entries (sample n) ↔ _
    rw [List.mem_cons,ih]
    omega

theorem distinct (n : Nat) : QueryBasis.width (entries (sample n)) id=n+1 := by
  rw [widthEq]
  let u := Numbering.used (entries (sample n)) id
  have e (x : Nat) : x∈u ↔ x∈List.range (n+1) := by
    simp [u,Numbering.image,keys]
    omega
  apply Nat.le_antisymm
  · have z := List.Nodup.length_le_of_subset (show u.Nodup from Holding.unique _)
      (show u⊆List.range (n+1) from fun _ h => (e _).mp h)
    simpa using z
  have z := List.Nodup.length_le_of_subset List.nodup_range
    (show List.range (n+1)⊆u from fun _ h => (e _).mpr h)
  simpa using z

#print axioms feasible
#print axioms only
#print axioms keys
#print axioms distinct
end QueryStar
end Cache

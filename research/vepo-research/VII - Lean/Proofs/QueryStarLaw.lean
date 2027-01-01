import QueryStarSplit
namespace Cache
namespace QueryStar
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare Cache.Support Cache.Recode Cache.Numbering Cache.QueryBasis
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

theorem extra (n : Nat) : Extra (sample n) id ↔ 0<n := by
  constructor
  · rintro ⟨x,h,p⟩
    have l := keys.mp h
    have v : x≠0 := p 0 (by simp [only])
    omega
  intro n0
  exact ⟨1,keys.mpr n0,by simp [only]⟩

theorem labels (n : Nat) : diversity (sample n) id = if n=0 then 1 else 2 := by
  classical
  unfold diversity
  rw [only]
  simp only [Numbering.used,List.map_cons,List.map_nil,distinctList,List.not_mem_nil,ite_false,List.length_cons,List.length_nil]
  split
  · next h =>
    have := (extra n).mp h
    rw [ite_eq_right (by omega : n≠0)]
  next h =>
    have r : n=0 := Nat.eq_zero_of_not_pos (fun p => h ((extra n).mpr p))
    rw [ite_eq_left r]

def compareBit (x y q : Nat) := answer y q == answer x q

def assign (n : Nat) (qs : List Nat) := number (sample n) (reads answer qs compareBit)

theorem correct {n : Nat} {qs : List Nat} :
    Faithful (corpus (sample n)) id (assign n qs) ↔ List.range n ⊆ qs := by
  have r : Honest (sample n) answer qs compareBit := by
    intro x _ y _ q _
    simp [compareBit]
  exact (QueryBasis.criterion (represents _) r).trans adequate

theorem law (n : Nat) :
    Plan single [] (sequence n) ∧ hits (sample n)=[0] ∧
    QueryBasis.width (entries (sample n)) id=n+1 ∧
    diversity (sample n) id=(if n=0 then 1 else 2) ∧
    Faithful (corpus (sample n)) id (assign n (List.range n)) ∧
    ∀ qs, Faithful (corpus (sample n)) id (assign n qs) → n ≤ qs.length :=
  ⟨feasible n,only n,distinct n,labels n,correct.mpr (fun _ p => p),
    fun qs h => (sharp n).2 qs (adequate.mpr (correct.mp h))⟩

#print axioms extra
#print axioms labels
#print axioms correct
#print axioms law
end QueryStar
end Cache

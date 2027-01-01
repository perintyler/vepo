import CubeMass
namespace Atlas
variable {n : Nat}

def prune (b : Bool) (cs : List (Cube (n+1))) := (cs.filter (ok b)).map rest
def ones (n : Nat) : Load n := fun _ => 1

theorem pruneLaw (b : Bool) (cs : List (Cube (n+1))) :
    branch b (tally cs)=tally (prune b cs) := by
  induction cs with
  | nil => rfl
  | cons c cs ih =>
    have h : branch b (tally (c::cs))=fun x =>
        branch b (bit c) x+branch b (tally cs) x := rfl
    rw [h,branchBit,ih]
    cases q : ok b c <;> simp [q,prune,tally]

def greedy : {n : Nat} → List (Cube n) → Point n
  | 0,_ => unit
  | _+1,cs =>
    let b := decide (mass (prune true cs) < mass (prune false cs))
    put b (greedy (prune b cs))

theorem greedyLaw (cs : List (Cube n)) : choose (ones n) (tally cs)=greedy cs := by
  induction n with
  | zero => rfl
  | succ n ih =>
    have u (b) : branch b (ones (n+1))=ones n := rfl
    have e : better (ones (n+1)) (tally cs)=
        decide (mass (prune true cs)<mass (prune false cs)) := by
      simp [better,u,pruneLaw,exactMass]
    rw [choose,greedy]
    dsimp only
    rw [e,u,pruneLaw,ih]

theorem totalOnes (n) : total (ones n)=2^n := by unfold ones; rw [flat,Nat.mul_one]

theorem fresh (cs : List (Cube n)) (h : mass cs<2^n) : tally cs (greedy cs)=0 := by
  rw [← greedyLaw]
  have s := descend (ones n) (tally cs) (by rwa [totalOnes,exactMass])
  exact Nat.eq_zero_of_le_zero (Nat.le_of_lt_succ s)

theorem absent (cs : List (Cube n)) (x : Point n) :
    tally cs x=0 ↔ ∀ c∈cs, ¬ Fits c x := by
  induction cs with
  | nil => simp [tally]
  | cons c cs ih =>
    have h := isBit c x
    simp only [tally,Nat.add_eq_zero_iff,ih,List.forall_mem_cons]
    grind

theorem stop (cs : List (Cube n)) (d : Clean (ones n) (tally cs)) :
    mass cs ≤ 2^n ∧ (mass cs=2^n ↔ ∀ x, ∃ c∈cs, Fits c x) := by
  have q := sound _ _ d
  rw [totalOnes,exactMass] at q
  refine ⟨q.1,q.2.trans ?_⟩
  unfold Covered ones
  have e (x) : 1 ≤ tally cs x ↔ ∃ c∈cs, Fits c x := by
    rw [show 1 ≤ tally cs x ↔ ¬ tally cs x=0 by omega, absent]
    simp
  exact forall_congr' e

def ValidTree : {n : Nat} → Load n → Load n → Prop
  | 0,c,u => total u=total c ↔ Covered c u
  | _+1,c,u => (total u=total c ↔ Covered c u) ∧
      ∀ b, ValidTree (branch b c) (branch b u)

theorem everyPrefix (c u : Load n) : ValidTree c u ↔ Clean c u := by
  induction n with
  | zero =>
    refine ⟨fun e x => ?_,fun d => (sound c u d).2⟩
    rw [unique x]
    by_cases h : c unit≤u unit
    · have p : Covered c u := fun y => by rw [unique y]; exact h
      exact Nat.le_of_eq (e.mpr p)
    · omega
  | succ n ih =>
    rw [ValidTree]
    constructor
    · intro h x
      rw [← eta x]
      exact (ih _ _).mp (h.2 (x 0)) _
    · exact fun d => ⟨(sound c u d).2,fun b => (ih _ _).mpr (fun x => d (put b x))⟩

#print axioms everyPrefix
#print axioms fresh
#print axioms stop
end Atlas

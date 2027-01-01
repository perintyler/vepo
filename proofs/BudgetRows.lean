import BudgetRangeLaw
namespace Cache
namespace BudgetCompare
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.BudgetRange
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A B D : Type} [DecidableEq K] [DecidableEq A] [DecidableEq B]
  {g : List (Arc A K E)} {h : List (Arc B K D)} {i : List A} {j : List B}
  {lo hi d : K → Nat} {m : Nat} {c : Cap K} {w v : List K}

def rows (g : List (Arc A K E)) := (sources g).map (holding (table g))

def valid (g : List (Arc A K E)) (i : List A) :=
  Valid (relation g) (fun s => s∈i)

theorem nodup (u : w∈rows g) : w.Nodup := by
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp u
  exact Holding.unique _

theorem checkRows :
    Holding.check g i c=true ↔ valid g i ∧ ∀ w∈rows g, Fits c w := by
  simp only [Holding.check,Bool.and_eq_true,Holding.good,equalCold]
  simp only [List.all_eq_true,testLaw,valid,Valid,rows,List.forall_mem_map]

def peak (r : List (List K)) (f : List K → Nat) : Nat :=
  (r.map f).foldr max 0

omit [DecidableEq K] in
theorem peakLaw {r : List (List K)} {f : List K → Nat} :
    peak r f ≤ m ↔ ∀ w∈r, f w ≤ m := by
  induction r with
  | nil => simp [peak]
  | cons w r ih =>
    change max (f w) (peak r f) ≤ m ↔ _
    simp [Nat.max_le,ih]

omit [DecidableEq K] in
theorem peakMem {r : List (List K)} {f : List K → Nat} (p : w∈r) :
    f w ≤ peak r f := peakLaw.mp (Nat.le_refl _) _ p

def minimum (g : List (Arc A K E)) (m : Nat) (d : K → Nat) : Cap K :=
  ⟨peak (rows g) List.length,max m (peak (rows g) (mass d)),d⟩

theorem leastCap (v : valid g i) :
    Holding.check g i (minimum g m d)=true := by
  apply checkRows.mpr
  exact ⟨v,fun _ u => ⟨nodup u,peakMem u,
    Nat.le_trans (peakMem (f:=mass d) u) (Nat.le_max_right _ _)⟩⟩

theorem lower (z : m≤c.bytes) (u : Holding.check g i c=true) :
    (minimum g m c.weight).entries≤c.entries ∧ (minimum g m c.weight).bytes≤c.bytes := by
  have h := (checkRows.mp u).2
  exact ⟨peakLaw.mpr (fun w l => (h w l).2.1),Nat.max_le.mpr
    ⟨z,peakLaw.mpr (fun w l => (h w l).2.2)⟩⟩

#print axioms nodup
#print axioms checkRows
#print axioms peakLaw
#print axioms peakMem
#print axioms leastCap
#print axioms lower
end BudgetCompare
end Cache

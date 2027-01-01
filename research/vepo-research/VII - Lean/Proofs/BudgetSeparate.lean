import BudgetMixed
namespace Cache
namespace BudgetCompare
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.BudgetRange
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {A B D : Type} [DecidableEq K] [DecidableEq A] [DecidableEq B]
  {g : List (Arc A K E)} {h : List (Arc B K D)} {i : List A} {j : List B}
  {lo hi d : K → Nat} {m : Nat} {c : Cap K} {w v : List K}

def separates (g : List (Arc A K E)) (i : List A)
    (h : List (Arc B K D)) (j : List B) (c : Cap K) : Bool :=
  Holding.check g i c && !Holding.check h j c

def find (g : List (Arc A K E)) (i : List A) (h : List (Arc B K D)) (j : List B)
    (m : Nat) (lo hi : K → Nat) :=
  (tests g h m lo hi).find? (separates g i h j)

def compareAll (g : List (Arc A K E)) (i : List A) (h : List (Arc B K D)) (j : List B)
    (m : Nat) (lo hi : K → Nat) :=
  (BudgetCompare.find g i h j m lo hi).isNone

theorem passes (p : compareAll g i h j m lo hi=true) (v : valid g i) :
    ∀ d∈tests g h m lo hi, Holding.check h j d=true := by
  rw [compareAll,Option.isNone_iff_eq_none,find,List.find?_eq_none] at p
  intro d u
  have f := p d u
  have a : Holding.check g i d=true := by
    rcases List.mem_cons.mp u with rfl|l
    · exact leastCap v
    obtain ⟨_,_,rfl⟩ := List.mem_map.mp l
    exact leastCap v
  simpa [separates,a] using f

theorem correct (p : compareAll g i h j m lo hi=true) (z : Admits m lo hi c)
    (u : Holding.check g i c=true) : Holding.check h j c=true := by
  have r := passes p (checkRows.mp u).1
  have base := checkRows.mp (r _ List.mem_cons_self)
  apply checkRows.mpr
  refine ⟨base.1,fun w q => ?_⟩
  have s := r _ (List.mem_cons_of_mem _ (List.mem_map_of_mem q))
  rw [asTip] at s
  have y := ((checkRows.mp s).2 w q).2.2
  exact ⟨nodup q,Nat.le_trans (base.2 w q).2.1 (lower z.1 u).1,cost (nodup q) z u y⟩

theorem witness (a : ∀ k, lo k≤hi k) (p : BudgetCompare.find g i h j m lo hi=some c) :
    Admits m lo hi c ∧ Holding.check g i c=true ∧ Holding.check h j c=false := by
  exact ⟨admitted a (List.mem_of_find?_eq_some p),by
    simpa [separates] using List.find?_some p⟩

theorem law (a : ∀ k, lo k≤hi k) :
    compareAll g i h j m lo hi=true ↔
    Implication m lo hi (relation g) (fun s => s∈i) (relation h) (fun s => s∈j) := by
  constructor
  · exact fun p _ z b => Holding.law.mp (correct p z (Holding.law.mpr b))
  intro b
  rw [compareAll,Option.isNone_iff_eq_none]
  cases p : BudgetCompare.find g i h j m lo hi with
  | none => rfl
  | some c =>
    obtain ⟨z,u,x⟩ := witness a p
    have := Holding.law.mpr (b c z (Holding.law.mp u))
    simp [x] at this

#print axioms passes
#print axioms correct
#print axioms witness
#print axioms law
end BudgetCompare
end Cache

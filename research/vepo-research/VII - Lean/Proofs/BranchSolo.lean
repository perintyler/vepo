import BranchPairRead
namespace Envelope
namespace HistoryBranchBias
open HistoryBranches HistoryPairCost Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n x y a b c k i j : Nat} {s t : Fin n → Bool} {w : Word}
variable {U : Extension} {d : Nat}

abbrev via (U : Extension) (s : Fin n → Bool) := Path U (graph s).row

def Solo (n : Nat) (U : Extension) :=
  Legal (visible n) U ∧ (∀ x, visible n x → ¬U.fresh x) ∧ Arms.Size U 1

def Favors (n : Nat) (U : Extension) :=
  ∃ x, U.fresh x ∧ 1∈U.parents x ∧ 0∉U.parents x ∧
    ∃ q : Fin n, q.val+2∈U.parents x

theorem sep (u : Solo n U) (s : Fin n → Bool) :
    Separate (visible n) (graph s).row U :=
  ⟨u.2.1,fun _ _ _ p => ⟨p.1,u.2.1 _ (Nat.le_of_lt_succ ((graph s).bound.2 _ _ _ p).2)⟩⟩

theorem sole (u : Solo n U) (p : U.fresh x) (q : U.fresh y) : x=y := by
  obtain ⟨l,b,h⟩ := u.2.2
  have a := h _ p
  have d := h _ q
  match l with
  | [] => simp at a
  | [_] => simp at a d;exact a.trans d.symm
  | _::_::_ => simp at b

theorem parent (u : Solo n U) (p : U.fresh x) (a : y∈U.parents x) : visible n y := by
  obtain ⟨r,h⟩ := u.1.2
  rcases h x p y a with z|⟨b,l⟩
  · exact z
  exact False.elim ((Nat.ne_of_lt l) (congrArg r (sole u b p)))

theorem oldPath (u : Solo n U) (p : visible n x) (h : via U s x c k) :
    (graph s).row x c k := by
  cases h with
  | old v => exact v
  | self a | step a => exact False.elim (u.2.1 x p a)

theorem samePath (t : Fin n → Bool) (d : c≠1) (h : via U s x c k) :
    via U t x c k := by
  induction h with
  | old v => exact .old (fixed t d v)
  | self a => exact .self a
  | step a b _ ih => exact .step a b (ih d)

#print axioms sep
#print axioms sole
#print axioms parent
#print axioms oldPath
#print axioms samePath
end HistoryBranchBias
end Envelope

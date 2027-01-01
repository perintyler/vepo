import StarPanelTags
namespace Envelope
namespace HistoryStarPanel
open Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n a x y i : Nat}

theorem separation {qs : List (Fin n)} :
    Enough (QueryStar.sample n) id (reply n) qs ↔ ∀ i, i∈qs := by
  constructor
  · intro h q
    obtain ⟨j,m,v⟩ := h 0 (by simp [QueryStar.only]) (q.val+1)
      (QueryStar.keys.mpr q.isLt) (by simp)
    have e : q=j := Fin.ext (Nat.succ.inj ((difference j).mp v))
    exact e.symm ▸ m
  intro h x p y z d
  have e : x=0 := by simpa [QueryStar.only] using p
  subst x
  cases y with
  | zero => exact False.elim (d rfl)
  | succ y =>
    let q : Fin n := ⟨y,QueryStar.keys.mp z⟩
    exact ⟨q,h q,(difference q).mpr rfl⟩

theorem profiles (n : Nat) : Represents (entries (QueryStar.sample n)) id (reply n) := by
  intro x u y v
  constructor
  · intro e q
    exact congrArg (fun z => reply n z q) e
  intro h
  have w : ∀ i : Fin n, x=i.val+1 ↔ y=i.val+1 := by
    intro i
    rw [← difference i,← difference i,h i]
  cases x with
  | zero =>
    cases y with
    | zero => rfl
    | succ y => exact False.elim (Nat.succ_ne_zero y
        ((w ⟨y,QueryStar.keys.mp v⟩).mpr rfl).symm)
  | succ x => exact ((w ⟨x,QueryStar.keys.mp u⟩).mp rfl).symm

theorem sharp (n : Nat) :
    Enough (QueryStar.sample n) id (reply n) (List.finRange n) ∧
    ∀ qs, Enough (QueryStar.sample n) id (reply n) qs → n≤qs.length := by
  refine ⟨separation.mpr List.mem_finRange,fun qs h => ?_⟩
  simpa using List.Nodup.length_le_of_subset (List.nodup_finRange n)
    (show List.finRange n ⊆ qs from fun i _ => separation.mp h i)

def pooled (n : Nat) : Panel (vis n) (n+1) (Fin n) Unit Unit :=
  ⟨hist n 0,request,(panel n).ok,fun _ _ => True,fun _ _ => .ready⟩

def groupReply (n x : Nat) := Joint.observe (contract (pooled n)) (hist n x)

theorem one (n : Nat) :
    Enough (QueryStar.sample n) id (groupReply n) [()] := by
  intro x p y z d
  have e : x=0 := by simpa [QueryStar.only] using p
  subst x
  refine ⟨(),by simp,?_⟩
  intro same
  have h : (∀ j : Fin n, True → passes (panel n) (hist n y) j) =
      (∀ j : Fin n, True → passes (panel n) (hist n 0) j) :=
    Shared.Answer.verdict.inj (D:=Unit) same
  cases y with
  | zero => exact d rfl
  | succ y =>
    let q : Fin n := ⟨y,QueryStar.keys.mp z⟩
    exact (pass q).mp ((Eq.mpr h (fun i _ => allPass (panel n) i)) q trivial) rfl

#print axioms separation
#print axioms profiles
#print axioms sharp
#print axioms one
end HistoryStarPanel
end Envelope

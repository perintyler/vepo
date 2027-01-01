import GroupCode
namespace Envelope
namespace HistoryGroupPanel
open HistoryStarPanel Rewire Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n m : Nat}

theorem separates (g : Menu n m) :
    Represents (entries (QueryStar.sample n)) id (observe g) ↔
    (∀ i : Fin n, (fun q => g q i)≠(fun _ => false)) ∧
    ∀ i j : Fin n, (∀ q, g q i=g q j) → i=j := by
  have a (i : Fin n) : column g (i.val+1)=(fun q => g q i) := by
    funext q
    simp [column]
  constructor
  · intro h
    constructor
    · intro i e
      exact Nat.succ_ne_zero _ ((h _ (QueryStar.keys.mpr i.isLt) 0
        (QueryStar.keys.mpr (Nat.zero_le _))).mpr ((same g).mpr ((a i).trans e)))
    intro i j p
    have d := (h _ (QueryStar.keys.mpr i.isLt) _ (QueryStar.keys.mpr j.isLt)).mpr
      ((same g).mpr ((a i).trans ((funext p).trans (a j).symm)))
    exact Fin.ext (Nat.succ.inj d)
  rintro ⟨u,v⟩ x hx y hy
  rw [same]
  refine ⟨fun h => congrArg (column g) h,fun h => ?_⟩
  cases x <;> cases y
  · rfl
  · exact False.elim (u ⟨_,QueryStar.keys.mp hy⟩ ((a _).symm.trans h.symm))
  · exact False.elim (u ⟨_,QueryStar.keys.mp hx⟩ ((a _).symm.trans h))
  · have e := v ⟨_,QueryStar.keys.mp hx⟩ ⟨_,QueryStar.keys.mp hy⟩
      (congrFun ((a _).symm.trans (h.trans (a ⟨_,QueryStar.keys.mp hy⟩))))
    exact congrArg (fun i : Fin n => i.val+1) e

theorem law (n m : Nat) :
    (∃ g : Menu n m, Represents (entries (QueryStar.sample n)) id (observe g)) ↔
    n+1≤2^m := by
  constructor
  · rintro ⟨g,h⟩
    have z := Numbering.size (f:=id) (l:=entries (QueryStar.sample n))
      (r:=label g) (v:=List.range (2^m)) (List.nodup_range (n:=n+1))
      (fun k p => ⟨k, QueryStar.keys.mpr (Nat.le_of_lt_succ (List.mem_range.mp p)), rfl⟩)
      (fun x _ => List.mem_range.mpr (fitsBits (column g x)))
      (fun x p y q e => (h x p y q).mpr ((compare g).mpr e))
    simpa using z
  intro h
  refine ⟨design n m id,fun x p y q => ?_⟩
  have a := QueryStar.keys.mp p
  have b := QueryStar.keys.mp q
  exact (realizes (m:=m) id a b (by simp;omega) (by simp;omega)).symm

#print axioms separates
#print axioms law
end HistoryGroupPanel
end Envelope

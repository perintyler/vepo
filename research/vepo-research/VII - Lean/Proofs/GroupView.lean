import GroupLaw
namespace Envelope
namespace GroupCache
open HistoryGroupPanel HistoryStarPanel Cache.Numbering Cache.Recode Shared Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder Cache.Compile Cache.BudgetCompare
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

variable {n m : Nat} {ts : List (List (Event X E))} {v : X → Nat} {eq : X → X → Bool}
  {x y : X} {g : Menu n m}

def site (n i : Nat) := if i≤n then i else 0

theorem bounded (n i : Nat) : site n i≤n := by
  unfold site
  split <;> omega

theorem atSite (g : Menu n m) (i : Nat) : label g i=label g (site n i) := by
  unfold site
  split
  · rfl
  next h =>
    apply congrArg HistoryGroupPanel.pack
    funext q
    cases i with
    | zero => rfl
    | succ j => simp [column,show ¬j<n from h]

def Compatible (ts : List (List (Event X E))) (f : X → K) (n : Nat) (v : X → Nat) :=
  ∀ x∈hits ts, ∀ y∈entries ts, ∀ z∈entries ts, site n (v y)=site n (v z) →
    (f y=f x ↔ f z=f x)

def key (v : X → Nat) (g : Menu n m) (x : X) := label g (v x)

theorem reports :
    key v g y=key v g x ↔ ∀ q, HistoryGroupPanel.observe g (v y) q=HistoryGroupPanel.observe g (v x) q :=
  (HistoryGroupPanel.compare g).symm

theorem required (a : Faithful (corpus ts) f (key v g)) :
    Compatible ts f n v ∧ diversity ts f ≤ 2^m := by
  constructor
  · intro x p y u z w h
    have e : key v g y=key v g z := by
      rw [key,key,atSite g (v y),atSite g (v z),h]
    have b := hit.mp p
    have c := got.mp u
    have d := got.mp w
    exact ⟨fun r => a.2 x b z d (e.symm.trans (a.1 x b y c r)),
      fun r => a.2 x b y c (e.trans (a.1 x b z d r))⟩
  exact (minimumLabels ts f _).mp ⟨_,List.range (2^m),a,
    fun x _ => List.mem_range.mpr (fitsBits (column g (v x))),by simp⟩

#print axioms bounded
#print axioms atSite
#print axioms reports
#print axioms required
end GroupCache
end Envelope

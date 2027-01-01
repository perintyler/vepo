import SuffixGrid
namespace CutModel
namespace Alignment
namespace Residual
open Records
variable {t p u v w : Word}

variable {c : Letter} {vs : List Nat} {n : Nat}

variable {A : Type} [DecidableEq A]

theorem distinct {B : Type} [BEq B] [LawfulBEq B] (ks : List B) : ks.eraseDups.Nodup := by
  cases ks with
  | nil => simp
  | cons x ks =>
    rw [List.eraseDups_cons,List.nodup_cons]
    exact ⟨by simp,distinct _⟩
termination_by ks.length
decreasing_by exact Nat.lt_succ_of_le (List.length_filter_le ..)

theorem runUnique (f : Site → Bool → A → A) (a : A) (us : List Nat) (ss : List Site) :
    (run f a us ss).Nodup := by
  cases ss with
  | nil => simp [run]
  | cons => rw [run];apply distinct

def live (us : List Nat) (ss : List Site) :=
  ((ss.map Site.i).filter (fun i => decide (i∈us))).eraseDups

theorem storedTrace (us : List Nat) (ss : List Site) (x : Bits) :
    trace us ss x∈(guesses (live us ss)).map (trace us ss) := by
  obtain ⟨y,m,q⟩ := guess (live us ss) x
  refine List.mem_map.mpr ⟨y,m,List.map_congr_left ?_⟩
  intro i r
  rw [q i (List.mem_eraseDups.mpr r)]

theorem boundStates (f : Site → Bool → A → A) (a : A) (us : List Nat)
    (ss : List Site) (vs : List A) (h : ∀ x, fold f a ss x∈vs) :
    (run f a us ss).length≤vs.length*2^(live us ss).length := by
  let ls := (guesses (live us ss)).map (trace us ss)
  have g : run f a us ss ⊆ grid ls vs := by
    intro v m
    obtain ⟨x,rfl⟩ := (reachable ..).mp m
    exact pairIn (storedTrace us ss x) (h x)
  have q := (runUnique ..).length_le_of_subset g
  simpa only [sizeGrid,ls,List.length_map,guessSize,Nat.mul_comm] using q

theorem rowStates (t : Word) (us : List Nat) (ss : List Site) :
    (run (single t) (table t []) us ss).length≤2^(t.length+(live us ss).length) := by
  rw [Nat.pow_add,← capacity]
  exact boundStates _ _ _ _ _ (fun x => by rw [singleLaw];exact fits _ _)

theorem quadStates (t : Word) (i j : Nat) (us : List Nat) (ss : List Site) :
    (run (sync t i j) (init t) us ss).length≤2^(4*t.length+(live us ss).length) := by
  rw [Nat.pow_add,← fourSize]
  apply boundStates
  intro x
  rw [syncLaw]
  exact pairIn (fits _ _) (pairIn (fits _ _) (pairIn (fits _ _) (fits _ _)))

#print axioms rowStates
#print axioms quadStates
end Residual
end Alignment
end CutModel

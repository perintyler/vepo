import BranchSizeCone
namespace Envelope
namespace HistoryBranchSize
open HistoryBranchHierarchy HistoryBranchAugment HistoryBranchCorpus HistoryBranchEdge HistoryBranchMask HistoryBranchLocal HistoryBranchTest HistoryBranchJoint HistoryBranchRaw HistoryBranchClass HistoryBranchWord HistoryBranches HistoryBranchPool HistoryBranchPair

variable {n : Nat} {s t g : Pattern n} {i : Fin n}
variable {qs : List (Fin n)} {x y c k : Nat} {w : Word}

variable {R : Type} {f : Pattern n → Word → R} {ws : List Word} {u v : Pattern n}
variable {A : Pattern n → Prop} {j : Fin n}

variable {k : Fin n} {l : List (Fin n)} {d : Nat}

open Cache Cache.Support Cache.QueryBasis HistoryFrontierTags HistoryFrontier Cache.Residence
  Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding Cache.BudgetOrder
  Cache.Compile Cache.BudgetCompare
variable {E O U : Type} {ts : List (List (Event (Pattern n) E))}

variable {D : List (Pattern n)} {rawOnly : Bool}

open HistoryBranchAdaptive HistoryBranchSupport
variable {gs : List (Pattern n)}

theorem sameSize {α : Type} {a b : List α} (ha : a.Nodup) (hb : b.Nodup)
    (e : ∀ x, x∈a ↔ x∈b) : a.length=b.length :=
  Nat.le_antisymm (ha.length_le_of_subset fun x => (e x).mp)
    (hb.length_le_of_subset fun x => (e x).mpr)

theorem splitCount {α : Type} (p : α → Bool) (l : List α) :
    (l.filter p).length+(l.filter fun x => !(p x)).length=l.length := by
  induction l with
  | nil => rfl
  | cons x l ih =>
    cases e : p x <;> simp [e] <;> omega

def opposites (s : Pattern n) := (cube n).filter (swapBit s)

theorem opp (s t : Pattern n) : t∈opposites s ↔ Swap s t := by
  simp [opposites,listed,swapLaw]

theorem division (s t : Pattern n) :
    Swap s t ↔ ¬Fixed s s t ∧ ¬Fixed (fun i => !(s i)) s t := by
  simp [Swap,Fixed]
  grind

theorem meet (s t : Pattern n) :
    Fixed s s t ∧ Fixed (fun i => !(s i)) s t ↔ t=s := by
  refine ⟨fun ⟨a,b⟩ => ?_,?_⟩
  · funext i
    cases e : s i with
    | false => exact (a i e).trans e
    | true => exact (b i (by simp [e])).trans e
  rintro rfl
  exact ⟨fun _ _ => rfl,fun _ _ => rfl⟩

theorem count (s : Pattern n) :
    (opposites s).length+2^(positive s).length+2^(n-(positive s).length)=2^n+1 := by
  obtain ⟨l,a,al,am⟩ := box s s
  obtain ⟨r,b,bl,bm⟩ := box (fun i => !(s i)) s
  have sz := splitCount s (List.finRange n)
  simp only [List.length_finRange] at sz
  have z : (positive (fun i => !(s i))).length=n-(positive s).length := by
    unfold positive
    omega
  rw [z] at bl
  have q (t : Pattern n) : present l t=true ↔ Fixed s s t := presentLaw.trans (am t)
  have p := splitCount (present l) r
  have one : (r.filter (present l)).length=[s].length := by
    apply sameSize (b.filter _) (by simp)
    intro t
    simp only [List.mem_filter,bm,q,List.mem_singleton,and_comm]
    exact meet s t
  let v := r.filter (fun t => !(present l t))
  have eq (t : Pattern n) : t∈v ↔ Fixed (fun i => !(s i)) s t ∧ ¬Fixed s s t := by
    simp only [v,List.mem_filter,bm,Bool.not_eq_true',Bool.eq_false_iff,Ne,q]
  have c := (once n).filter (swapBit s)
  have d : (opposites s ++ l ++ v).Nodup := by
    rw [List.nodup_append,List.nodup_append]
    refine ⟨⟨c,a,?_⟩,b.filter _,?_⟩
    · rintro x u _ w rfl
      exact (division _ _ |>.mp ((opp _ _).mp u)).1 ((am _).mp w)
    rintro x u _ w rfl
    obtain ⟨f,h⟩ := (eq _).mp w
    rcases List.mem_append.mp u with o|m
    · exact (division _ _ |>.mp ((opp _ _).mp o)).2 f
    exact h ((am _).mp m)
  have y := sameSize d (once n) (by
    intro t
    simp only [List.mem_append,eq,am,opp,division,listed]
    grind)
  rw [List.length_append,List.length_append] at y
  have f : (cube n).length=2^n := by simp [cube]
  change _ + v.length = _ at p
  rw [one] at p
  simp only [List.length_cons,List.length_nil] at p
  omega

#print axioms sameSize
#print axioms splitCount
#print axioms opp
#print axioms division
#print axioms meet
#print axioms count
end HistoryBranchSize
end Envelope

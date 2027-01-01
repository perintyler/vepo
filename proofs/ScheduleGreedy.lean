import ScheduleTight
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical

noncomputable def heavy (bs : List (Block X S)) (k : Nat) :=
  masks (bs.filter fun b => decide (k≤rank b.2))

def certificate (bs cs : List (Block X S)) :=
  free (masks bs) ∧ (∀ b∈bs, b∈cs) ∧ ∀ c∈cs, Span (heavy bs (rank c.2)) c.1

noncomputable def scan : List (Block X S) → List (Block X S)
  | [] => []
  | b::bs =>
    let t := scan bs
    if Span (masks t) b.1 then t else b::t

noncomputable def prior (x y : Block X S) := decide (rank x.2≤rank y.2)

theorem raise {k : Nat} (p : Span (heavy bs k) a) (b : Block X S) :
    Span (heavy (b::bs) k) a := by
  apply pass _ p
  apply includeAll
  intro g m
  obtain ⟨c,l,rfl⟩ := List.mem_map.mp m
  obtain ⟨n,w⟩ := List.mem_filter.mp l
  exact List.mem_map.mpr ⟨_,List.mem_filter.mpr ⟨List.mem_cons_of_mem _ n,w⟩,rfl⟩

theorem scans (p : bs.Pairwise (fun x y => prior x y=true)) :
    certificate (scan bs) bs := by
  induction bs with
  | nil => exact ⟨trivial,fun _ h => h,by simp⟩
  | cons b bs ih =>
    obtain ⟨e,v⟩ := List.pairwise_cons.mp p
    obtain ⟨l,u,w⟩ := ih v
    by_cases h : Span (masks (scan bs)) b.1
    · simp only [scan,h,ite_true]
      refine ⟨l,fun _ m => List.mem_cons_of_mem _ (u _ m),?_⟩
      intro c m
      rcases List.mem_cons.mp m with rfl|n
      · apply pass _ h
        apply includeAll
        intro g r
        obtain ⟨t,q,rfl⟩ := List.mem_map.mp r
        exact List.mem_map.mpr ⟨_,List.mem_filter.mpr ⟨q,e _ (u _ q)⟩,rfl⟩
      exact w _ n
    simp only [scan,h,ite_false]
    refine ⟨⟨h,l⟩,?_,?_⟩
    · intro c m
      rcases List.mem_cons.mp m with rfl|n
      · exact List.mem_cons_self
      exact List.mem_cons_of_mem _ (u _ n)
    intro c m
    rcases List.mem_cons.mp m with rfl|n
    · exact .feature (List.mem_map.mpr ⟨_,List.mem_filter.mpr
        ⟨List.mem_cons_self,decide_eq_true (Nat.le_refl _)⟩,rfl⟩)
    exact raise (w _ n) _

noncomputable def greedy (cs : List (Block X S)) := scan (cs.mergeSort prior)

theorem certifies (cs : List (Block X S)) : certificate (greedy cs) cs := by
  have p := List.pairwise_mergeSort (le:=@prior X S)
    (by simp [prior];intros;omega) (by simp [prior];intros;omega) cs
  obtain ⟨u,v,w⟩ := scans p
  exact ⟨u,fun _ m => List.mem_mergeSort.mp (v _ m),fun _ m => w _ (List.mem_mergeSort.mpr m)⟩

#print axioms certifies
end Schedule
end Shared

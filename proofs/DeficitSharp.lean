import DeficitCount
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

open scoped Classical
variable {Y : Type} {h : Y → X} {u : Feature Y}

variable {ms : List (Feature S)} {r : X × S → Prop} {x : X}

variable {bits : List (S → Bool)} {ts : List (X → Bool)} {groups : List (Group X S)}

namespace Deficit

variable {xs : List X}

theorem two (x : X) (n : ts≠[]) :
    2≤onRows (rare x) (outputs (gate,ts)) := by
  let i := fun z : legal (rare x) => z.val
  let a := tensor (test gate) (ones X)
  obtain ⟨_,m⟩ := List.exists_mem_of_ne_nil _ n
  obtain ⟨l,u,_⟩ := inverseFlags m (self (outputs (gate,ts)))
  have v : covers (outputs (gate,ts)) [ones (X × Bool),a] := by
    intro f h
    rcases List.mem_cons.mp h with rfl|p
    · exact l
    obtain rfl := List.mem_singleton.mp p
    exact u
  have b := monotone (imageCover i v)
  have p : rank [along i a]=1 := by
    apply nonzeroRank (x:=⟨(x,true),Or.inr rfl⟩)
    change (1 : Rat)*1≠0
    rw [Rat.one_mul];decide
  have q : ¬Span [along i a] (ones (legal (rare x))) := by
    intro t
    obtain ⟨_,w,h⟩ := nonzero t (show ones (legal (rare x)) ⟨(x,false),Or.inl rfl⟩≠0
      by change (1 : Rat)≠0;decide)
    obtain rfl := List.mem_singleton.mp w
    exact h (Rat.zero_mul 1)
  change rank (ones (legal (rare x))::[along i a])≤_ at b
  rw [increase q,p] at b
  exact b

theorem sharp (x : X) (d : xs.Nodup) (c : ∀ x, x∈xs) (n : ts≠[])
    (h : gap (rare x) (outputs (gate,ts))=worst (rare x) xs [gate]) :
    max 1 (xs.length-1)≤ts.length := by
  haveI : Nonempty X := ⟨x⟩
  have b : valid [(gate,ts)] := by simp [valid,n]
  have l := (taggedLaw b).1
  simp only [amount,List.flatMap_cons,List.flatMap_nil,List.append_nil,List.map_cons,
    List.map_nil,List.sum_cons,List.sum_nil,Nat.add_zero] at l
  have u : rank (localCols (gate,ts))≤ts.length+1 :=
    by simpa [localCols] using (choiceLaw (localCols (gate,ts))).2.2.2
  rw [rareWorst x d c] at h
  unfold gap at h
  have t := two x n
  have := List.length_pos_iff.mpr n
  omega

#print axioms two
#print axioms sharp
end Deficit
end Schedule
end Shared

import ScheduleStock
namespace Shared
namespace Schedule
open Profiles.Linear
variable {X S : Type} {fs gs us vs : List (Feature X)} {f g : Feature X} {k : Nat}

variable {a : Feature S} {bs cs : List (Block X S)}

variable {ts vs' : List (X → Bool)} {g' : Group X S} {groups : List (Group X S)}

def refill (n : Nat) (ts : List (X → Bool)) :=
  ts ++ List.replicate (n-ts.length) (fun _ : X => true)

theorem discard (n : Nat) (ts : List (X → Bool)) :
    f∈ones X::(refill n ts).map test ↔ f∈ones X::ts.map test := by
  simp only [refill,List.map_append,List.mem_cons,List.mem_append,List.mem_map,List.mem_replicate]
  have r : test (fun _ : X => true)=ones X := rfl
  grind

noncomputable def swap (ts : List (X → Bool)) (g : Group X S) : Group X S :=
  (g.1,refill g.2.length (ts.drop ((stock ts).length-rank (localCols g))))

theorem sameLength (ts : List (X → Bool)) (g : Group X S) : (swap ts g).2.length=g.2.length := by
  have h := (choiceLaw (localCols g)).2.2.2
  simp only [swap,refill,stock,List.length_drop,List.length_replicate,List.length_append,
    List.length_cons,List.length_nil,List.length_map]
  have e : (localCols g).length=g.2.length+1 := by simp [localCols]
  omega

theorem sameSet [Nonempty X] (ts : List (X → Bool)) (g : Group X S) (f : Feature X) :
    f∈localCols (swap ts g) ↔ f∈suffix (stock ts) (localCols g) := by
  have h : (stock ts).length-rank (localCols g)≤(ts.map test).length := by
    have e := atLeast g
    simp only [stock,List.length_append,List.length_cons,List.length_nil]
    omega
  rw [suffix]
  generalize m : (stock ts).length-rank (localCols g)=k at h ⊢
  change f∈ones X::(refill g.2.length (ts.drop ((stock ts).length-rank (localCols g)))).map test ↔ _
  rw [discard,m,stock,List.drop_append_of_le_length h,← List.map_drop]
  simp
  grind

theorem sameLocal [Nonempty X] (p : fits (suffix (stock ts)) (fields groups))
    (l : g'∈groups) : rank (localCols (swap ts g'))=rank (localCols g') := by
  have w : rank (suffix (stock ts) (localCols g'))=rank (localCols g') :=
    p (liftGroup g') (List.mem_cons_of_mem _ (List.mem_map_of_mem l))
  exact Eq.trans (same (includeAll (fun _ h => (sameSet _ _ _).mpr h))
    (includeAll (fun _ h => (sameSet _ _ _).mp h))) w

theorem constantSuffix [Nonempty X] (ts : List (X → Bool)) :
    suffix (stock ts) [ones X]=[ones X] := by
  simp [suffix,constantCost,stock]

theorem sameFields [Nonempty X] (ts : List (X → Bool)) (groups : List (Group X S))
    (f : Feature (X × S)) :
    f∈pack (fields (groups.map (swap ts))) ↔
      f∈pack ((fields groups).map (relabel (suffix (stock ts)))) := by
  simp only [fields,List.map_cons,List.map_map,Function.comp_def,pack,relabel,constantSuffix,
    List.flatMap_cons,List.mem_append,List.mem_flatMap,List.mem_map,liftGroup]
  apply or_congr Iff.rfl
  constructor
  · rintro ⟨_,⟨g,m,rfl⟩,x,h,e⟩
    exact ⟨_,⟨g,m,rfl⟩,x,(sameSet ts g x).mp h,e⟩
  rintro ⟨_,⟨g,m,rfl⟩,x,h,e⟩
  exact ⟨_,⟨g,m,rfl⟩,x,(sameSet ts g x).mpr h,e⟩

#print axioms sameFields
end Schedule
end Shared

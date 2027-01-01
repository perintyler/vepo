import ViewBundleLaw
namespace Cache
namespace ViewMerge
open ViewBundle ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

variable {J : Type} {fine : X → J} {cap : Cap J} {proj : J → K}
  {projector : View J E → View K E}

variable {T : X → Prop} {l : List X}

variable {i j a b : X}

open Classical in
noncomputable def tag (E : Type) (i j : X) (l : List X) (a : X) : List (Event X E) :=
  l.map fun v => (.ok (if v=a then i else j),false)

noncomputable def train (E : Type) (i j : X) (l : List X) (a : X) :=
  tag E i j l a ++ requests E false l

def paths (E : Type) (i j : X) (l : List X) (q : List (Event X E)) :=
  ∃ a, q=train E i j l a

def asks (E : Type) (i j : X) (l : List X) (q : List (Event X E)) (a : X) :=
  a∈l ∧ q=train E i j l a

theorem quiet : Silent (paths E i j l) := by
  rintro q ⟨a,rfl⟩ x h
  rcases List.mem_append.mp h with h|h <;> obtain ⟨v,_,rfl⟩ := List.mem_map.mp h <;> rfl

theorem hide (e : fine i=fine j) :
    (train E i j l a).map (encode fine)=(train E i j l b).map (encode fine) := by
  simp only [train,tag,List.map_append,List.map_map]
  congr 1
  rw [List.map_inj_left]
  intro v _
  simp only [Function.comp_apply,encode]
  split <;> split <;> simp [e]

theorem signal (e : f i≠f j) (m : a∈l)
    (z : (tag E i j l a).map (encode f)=(tag E i j l b).map (encode f)) :
    a=b := by
  simp only [tag,List.map_map,List.map_inj_left] at z
  by_cases v : a=b
  · exact v
  have h := z a m
  simp [encode,v,e] at h

theorem readTag :
    ((train E i j l a).map (encode f)).take l.length=(tag E i j l a).map (encode f) := by
  rw [train,List.map_append,List.take_append_of_le_length (by simp [tag]),
    List.take_of_length_le (by simp [tag])]

theorem data :
    ((train E i j l a).map (encode f)).drop l.length=(requests E false l).map (encode f) := by
  rw [train,List.map_append]
  have h : ((tag E i j l a).map (encode f)).length=l.length := by simp [tag]
  exact h ▸ List.drop_left

#print axioms quiet
#print axioms hide
#print axioms signal
#print axioms readTag
#print axioms data
end ViewMerge
end Cache

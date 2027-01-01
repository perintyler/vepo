import ViewProbesCases
namespace Cache
namespace ViewMinimum
open ViewProbes ViewSample ViewCertificate ViewMerge ViewBundle ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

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

variable {xs ys : List X} {ok : X → Bool}

variable {bs : List X}

def Basis (bs : List X) (ok : X → Bool) (f : X → K) :=
  Reaches bs ok f ∧ (∀ x∈bs, ok x=true) ∧ (bs.map f).Nodup

def basis [DecidableEq K] (ys : List X) (ok : X → Bool) (f : X → K) :=
  reps f (ys.filter ok)

theorem make [DecidableEq K] (h : Reaches ys ok f) : Basis (basis ys ok f) ok f := by
  refine ⟨?_,fun _ m => (List.mem_filter.mp (included _ _ m)).2,uniqueKeys ..⟩
  intro x t
  obtain ⟨a,u,v,e⟩ := h x t
  obtain ⟨b,r,z⟩ := List.mem_map.mp (represented (fine:=f) (List.mem_filter.mpr ⟨u,v⟩))
  exact ⟨b,r,(List.mem_filter.mp (included _ _ r)).2,z.trans e⟩

theorem lower (b : Basis bs ok f) (h : Reaches xs ok f) :
    bs.length≤(xs.filter ok).length := by
  have sub : bs.map f⊆(xs.filter ok).map f := by
    intro k v
    obtain ⟨x,m,rfl⟩ := List.mem_map.mp v
    obtain ⟨a,r,t,e⟩ := h x (b.2.1 x m)
    exact List.mem_map.mpr ⟨a,List.mem_filter.mpr ⟨r,t⟩,e⟩
  simpa using b.2.2.length_le_of_subset sub

theorem bound (b : Basis bs ok f) (h : Reaches xs ok f) :
    bs.length≤xs.length := Nat.le_trans (lower b h) (List.length_filter_le ..)

theorem skipped {u : X → Bool} (m : i∈xs) (z : u i=false) :
    (xs.filter u).length<xs.length := by
  have e := List.length_filter_le u xs
  apply Nat.lt_of_le_of_ne e
  intro v
  have h := List.filter_eq_self.mp (List.filter_sublist.eq_of_length v) i m
  simp [z] at h

theorem two (b : Basis bs ok f) (h : Reaches xs ok f) (m : i∈xs) (n : j∈xs)
    (u : ok i=false) (v : ok j=false) (e : i≠j) : bs.length+2≤xs.length := by
  classical
  let p := fun x => decide (x≠i)
  have g : Reaches (xs.filter p) ok f := by
    intro a t
    obtain ⟨x,r,s,w⟩ := h a t
    have z : x≠i := by rintro rfl; simp [u] at s
    exact ⟨x,List.mem_filter.mpr ⟨r,decide_eq_true z⟩,s,w⟩
  have a := lower b g
  have c := skipped (u:=p) m (by simp [p])
  have d := skipped (List.mem_filter.mpr ⟨n,show p j=true from decide_eq_true e.symm⟩) v
  omega

theorem repeatKey (b : Basis bs ok f) (h : Reaches xs ok f) (m : i∈xs) (n : j∈xs)
    (u : ok i=true) (e : i≠j) (z : f i=f j) : bs.length+1≤xs.length := by
  classical
  let p := fun x => decide (x≠j)
  have g : Reaches (xs.filter p) ok f := by
    intro a t
    obtain ⟨x,r,s,w⟩ := h a t
    by_cases v : x=j
    · exact ⟨i,List.mem_filter.mpr ⟨m,decide_eq_true e⟩,u,z.trans (v ▸ w)⟩
    exact ⟨x,List.mem_filter.mpr ⟨r,decide_eq_true v⟩,s,w⟩
  have a := bound b g
  have c := skipped (u:=p) n (by simp [p])
  omega

#print axioms make
#print axioms lower
#print axioms bound
#print axioms skipped
#print axioms two
#print axioms repeatKey
end ViewMinimum
end Cache

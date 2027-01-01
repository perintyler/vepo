import ViewMergeSignal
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

def points (f : X → K) (i j : X) (l : List X) (q : List (Event K E)) (k : K) :=
  ∃ a∈l, q.take l.length=(tag E i j l a).map (encode f) ∧ f a=k

noncomputable def select (f : X → K) (i j : X) (l : List X) (v : View K E) :=
  retain (points f i j l v.1) (v.1.drop l.length,[])

theorem holds :
    k∈select f i j l v ↔
    k∈Residence.used (v.1.drop l.length) ∧ points f i j l v.1 k := retained

theorem fits (e : f i≠f j) (h : ∀ a∈l, Fits c [f a]) (v : View K E) :
    Fits c (select f i j l v) := by
  by_cases r : ∃ k, points f i j l v.1 k
  · obtain ⟨_,a,m,g,rfl⟩ := r
    apply shrink (h a m) (distinct ..)
    intro k b
    obtain ⟨z,_,t,rfl⟩ := (holds.mp b).2
    rw [signal e m (g.symm.trans t)]
    simp
  have z : select f i j l v=[] :=
    List.eq_nil_iff_forall_not_mem.mpr fun k b => r ⟨k,(holds.mp b).2⟩
  simp [z,Fits]

theorem step (q : List (Event K E)) (x : Event K E) (y t : List (Event K E)) :
    Allowed (select f i j l (q,y)) x (select f i j l (q++[x],t)) := by
  intro k b
  obtain ⟨g,a,m,z,r⟩ := holds.mp b
  change k∈Residence.used ((q++[x]).drop l.length) at g
  change (q++[x]).take l.length=_ at z
  by_cases u : l.length≤q.length
  · rw [List.take_append_of_le_length u] at z
    rw [List.drop_append_of_le_length u] at g
    obtain ⟨e,v,w⟩ := List.mem_filterMap.mp g
    rcases List.mem_append.mp v with v|v
    · exact .inl (holds.mpr ⟨List.mem_filterMap.mpr ⟨_,v,w⟩,a,m,z,r⟩)
    rw [List.mem_singleton.mp v] at w
    right
    cases p : x.1 <;> simp [p,Except.toOption] at w ⊢ <;> assumption
  rw [List.drop_of_length_le (by simp;omega)] at g
  cases g

theorem value (m : a∈l) :
    f a∈select f i j l (observe f 0 (train E i j l a) []) := by
  apply holds.mpr
  simp only [observe,data]
  exact ⟨supplied m,a,m,readTag,rfl⟩

#print axioms holds
#print axioms fits
#print axioms step
#print axioms value
end ViewMerge
end Cache

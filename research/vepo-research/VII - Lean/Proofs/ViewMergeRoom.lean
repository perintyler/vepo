import ViewMergeNeed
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

def Live (T : X → Prop) (f : X → K) (c : Cap K) (fine : X → J) (k : J) :=
  ∃ x, T x ∧ Fits c [f x] ∧ fine x=k

def Together (T : X → Prop) (f : X → K) (c : Cap K) (fine : X → J) (cap : Cap J) :=
  ∃ u, Fits cap u ∧ ∀ k, Live T f c fine k → k∈u

def Limited (T : X → Prop) (f : X → K) (c : Cap K) (fine : X → J) (cap : Cap J) :=
  ∀ l : List X, (∀ x∈l, T x ∧ Fits c [f x]) → (l.map fine).Nodup →
    l.length≤cap.entries+1 → Fits cap (l.map fine)

theorem represent {ks : List J} (h : ∀ k∈ks, Live T f c fine k) :
    ∃ l : List X, l.map fine=ks ∧ ∀ x∈l, T x ∧ Fits c [f x] := by
  induction ks with
  | nil => exact ⟨[],rfl,by simp⟩
  | cons k ks ih =>
    obtain ⟨x,z,r,rfl⟩ := h k (by simp)
    obtain ⟨l,rfl,b⟩ := ih (fun _ t => h _ (.tail _ t))
    exact ⟨x::l,rfl,by simp [z,r];exact b⟩

theorem limited (h : AllTargets T f c fine cap) : Limited T f c fine cap := by
  intro l t n _
  exact shrink (h l t) n (fun _ z => Cache.mem.mpr (List.mem_map.mp z))

theorem enough (h : Limited T f c fine cap) : Together T f c fine cap := by
  apply ViewBatch.compact
  intro ks n a u
  obtain ⟨l,rfl,b⟩ := represent a
  exact h l b n (by simpa using u)

theorem all (h : Together T f c fine cap) : AllTargets T f c fine cap := by
  obtain ⟨u,b,g⟩ := h
  intro l t
  apply shrink b (distinct ..)
  intro j m
  obtain ⟨x,v,rfl⟩ := Cache.mem.mp m
  exact g _ ⟨x,(t x v).1,(t x v).2,rfl⟩

theorem sufficient (ns : NoSplit T f c fine) (h : Together T f c fine cap) :
    PreservesEach E T f c fine cap := by
  intro L A w a r d p
  by_cases b : ∃ x, Demand (union L A) x
  · obtain ⟨x,v⟩ := b
    obtain ⟨u,k,t⟩ := h
    exact coarsen a p (ns ⟨x,r _ v,paid p v⟩) (within k t)
      (fun y m => ⟨y,r y m,paid p m,rfl⟩)
  exact idle a p b

#print axioms represent
#print axioms limited
#print axioms enough
#print axioms all
#print axioms sufficient
end ViewMerge
end Cache

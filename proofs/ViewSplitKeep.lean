import ViewRefineCases
namespace Cache
namespace ViewSplit
open ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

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

variable {D : K → Prop}

open Classical in
noncomputable def retain (D : K → Prop) (v : View K E) :=
  pack id ((Residence.used v.1).filter fun k => decide (D k))

theorem retained : k∈retain D v ↔ k∈Residence.used v.1 ∧ D k := by
  simp [retain,Cache.mem]

theorem available {p : O → List K} (h : Follows L g f c p)
    (a : L (q++y)) (b : k∈p (g q y)) : k∈Residence.used (q.map (encode f)) := by
  rw [← List.reverse_reverse q] at a b ⊢
  generalize q.reverse=t at a b ⊢
  induction t generalizing y with
  | nil => rw [List.reverse_nil,h.1 y a] at b; cases b
  | cons z t ih =>
    rw [List.reverse_cons] at a b ⊢
    let q := t.reverse
    have l : L (q++z::y) := by simpa using a
    rw [List.map_append,List.map_singleton]
    rcases (h.2.2 q z y l).2 _ b with b|b
    · obtain ⟨t,m,r⟩ := List.mem_filterMap.mp (ih l b)
      exact List.mem_filterMap.mpr ⟨_,List.mem_append_left _ m,r⟩
    exact List.mem_filterMap.mpr ⟨encode f z,by simp,by simp [b,Except.toOption]⟩

def Ready (L : List (Event X E) → Prop) (f : X → K) :=
  ∀ q x y, L (q++x::y) → Hit (Residence.used (q.map (encode f))) (encode f x)

theorem prior {p : O → List K} (h : Follows L g f c p) : Ready L f := by
  rintro q ⟨r,b⟩ y a
  have u := (h.2.2 _ _ _ a).1
  cases b <;> cases r
  · trivial
  · trivial
  · exact u
  exact available h a u

theorem transition (D : K → Prop) :
    Allowed (retain D (observe f d q (x::y))) (encode f x)
      (retain D (observe f d (q++[x]) y)) := by
  intro k a
  obtain ⟨b,h⟩ := retained.mp a
  simp only [observe,List.map_append,List.map_singleton] at b
  obtain ⟨z,m,r⟩ := List.mem_filterMap.mp b
  rcases List.mem_append.mp m with m|m
  · exact .inl (retained.mpr ⟨List.mem_filterMap.mpr ⟨z,m,r⟩,h⟩)
  rw [List.mem_singleton.mp m] at r
  right
  cases e : (encode f x).1 <;> simp [e,Except.toOption] at r ⊢ <;> assumption

#print axioms retained
#print axioms available
#print axioms prior
#print axioms transition
end ViewSplit
end Cache

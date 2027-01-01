import ViewBatchExample
namespace Cache
namespace ViewBatch
open ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

variable {I : Type} {R : Moves O K E} {T : I → Moves O K E}
  {J : I → Prop} {init : O → Prop} {ks : List K}

def lastKey (t : List (Event Nat Unit)) := ((t.getLast?.bind fun x => x.1.toOption).getD 0)

theorem finalHit {q y : List (Event Nat Unit)} {x : Event Nat Unit} {i : Nat}
    (m : q++x::y=road n++[request i]) (b : x.2=true) :
    q=road n ∧ x=request i ∧ y=[] := by
  rcases List.append_eq_append_iff.mp m with ⟨l,h,z⟩|⟨l,h,z⟩
  · cases l with
    | nil => simp_all
    | cons e l =>
      have v := (List.cons.inj z).1
      have u := unmarked (n:=n) (x:=x) (by rw [h,v];simp)
      simp [b] at u
  rcases List.append_eq_singleton_iff.mp z.symm with ⟨rfl,k⟩|⟨_,k⟩
  · rw [List.append_nil] at h
    exact ⟨h,(List.cons.inj k).1,(List.cons.inj k).2⟩
  cases k

theorem knownEnd (y : List (Event Nat Unit)) :
    labelAt (sourceOf n) id (road n) 0 (road n) y=observe id 0 (road n) [] := by
  have u : known (sourceOf n) id 0 (observe id 0 (road n) y) :=
    ⟨road n,[],by simp [sourceOf],by simp [observe]⟩
  unfold labelAt revised old
  rw [used u]
  simp [observe]

theorem small {us : List (List (Event Nat Unit))}
    (h : Inside (trips n) us) (z : us.length≤n) :
    ViewFirst.Possible (sourceOf n) (corpus us) id (road n) (room n) := by
  have b := basePolicy (l:=us.map lastKey) (n:=n) (by simpa)
  refine ⟨0,save n (us.map lastKey),?_⟩
  apply ViewReset.extend (d:=0) (g₀:=id) (s:=observe id 0 [] (road n))
    (f:=id) (L:=sourceOf n) ⟨road n,rfl,rfl⟩ b
  intro q x y m
  cases v : x.2
  · obtain ⟨e,k⟩ := x
    change k=false at v
    subst k
    cases e <;> trivial
  rcases m with m|m
  · have u : x ∈ road n := by rw [← show q++x::y=road n from m];simp
    simp [unmarked u] at v
  obtain ⟨i,r,a⟩ := h _ m
  obtain ⟨rfl,rfl,rfl⟩ := finalHit a v
  change i∈save n _ (labelAt (sourceOf n) id (road n) 0 _ _)
  rw [knownEnd,residentMem]
  refine ⟨r,List.mem_map.mpr ⟨_,m,?_⟩,?_⟩
  · simp only [lastKey,List.getLast?_concat]
    rfl
  apply List.mem_filterMap.mpr
  exact ⟨encode id (get i),List.mem_map_of_mem (List.mem_map_of_mem
    (List.mem_range.mpr (Nat.lt_succ_of_le r))),rfl⟩

theorem big (n : Nat) :
    ¬ViewFirst.Possible (sourceOf n) (trips n) id (road n) (room n) := by
  have a : sourceOf n (road n) := rfl
  have h : First (sourceOf n) id (room n) 0 :=
    ⟨⟨_,basePolicy (l:=[]) (Nat.zero_le _)⟩,fun _ _ => Nat.zero_le _⟩
  intro z
  obtain ⟨p,b⟩ := (firstLaw a h).mp z
  have v : List.range (n+1) ⊆ p (observe id 0 (road n) []) := by
    intro i m
    have r : trips n (road n++[request i]) :=
      ⟨i,Nat.le_of_lt_succ (List.mem_range.mp m),rfl⟩
    have t : i ∈ p (labelAt (sourceOf n) id (road n) 0 (road n) [request i]) :=
      (b.2.2 _ _ _ (.inr r)).1
    rwa [knownEnd] at t
  have j := (ViewReset.restrict (L:=sourceOf n) (fun _ m => .inl m) b).2.1
    (road n) [] (by simp [sourceOf])
  have x : (List.range (n+1)).length ≤ n :=
    Nat.le_trans (List.nodup_range.length_le_of_subset v) j.2.1
  simp at x
  omega

theorem sharp (n : Nat) :
    ∃ us, Inside (trips n) us ∧ us.length=n+1 ∧
      ¬ViewFirst.Possible (sourceOf n) (corpus us) id (road n) (room n) ∧
      ∀ vs, Inside (corpus us) vs → vs.length≤n →
        ViewFirst.Possible (sourceOf n) (corpus vs) id (road n) (room n) := by
  obtain ⟨us,h,z,t⟩ := failure (show sourceOf n (road n) from rfl) (big n)
  have m : ¬us.length≤n := fun p => t (small h p)
  change us.length≤n+1 at z
  exact ⟨us,h,by omega,t,fun _ a b => small (fun _ r => h _ (a _ r)) b⟩

#print axioms sharp
#print axioms finalHit
#print axioms knownEnd
#print axioms small
#print axioms big
end ViewBatch
end Cache

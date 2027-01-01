import ViewBatchForce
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

theorem compact {P : K → Prop}
    (b : ∀ ks : List K, ks.Nodup → (∀ k, k∈ks → P k) → ks.length≤c.entries+1 → Fits c ks) :
    ∃ ks, Fits c ks ∧ ∀ k, P k → k∈ks := by
  apply Classical.byContradiction
  intro no
  have grow : ∀ n, n≤c.entries+1 →
      ∃ ks : List K, ks.Nodup ∧ (∀ k, k∈ks → P k) ∧ ks.length=n := by
    intro n
    induction n with
    | zero => exact fun _ => ⟨[],by simp⟩
    | succ n ih =>
      intro z
      obtain ⟨ks,r,h,v⟩ := ih (by omega)
      have bad : ∃ k, P k ∧ k∉ks := by
        apply Classical.byContradiction
        intro p
        exact no ⟨ks,b ks r h (by omega),fun k w => Classical.byContradiction
          fun u => p ⟨k,w,u⟩⟩
      obtain ⟨k,a,t⟩ := bad
      refine ⟨k::ks,List.nodup_cons.mpr ⟨t,r⟩,?_,by simp [v]⟩
      intro x j
      rcases List.mem_cons.mp j with rfl|w
      · exact a
      exact h x w
  obtain ⟨ks,r,h,v⟩ := grow (c.entries+1) (Nat.le_refl _)
  have j := (b ks r h (by omega)).2.1
  omega

def Small (R : Moves O K E) (T : I → Moves O K E) (J : I → Prop)
    (init : O → Prop) (c : Cap K) :=
  ∀ is : List I, Inside J is → is.length≤c.entries+1 →
    ∃ u, Implements (attach R T (fun i => i∈is)) init c u

theorem space (a : Small R T J init c) : Space (attach R T J) c := by
  intro s
  apply compact
  intro ks z r h
  obtain ⟨is,m,u,p⟩ := many r
  obtain ⟨v,b⟩ := a is m (Nat.le_trans u h)
  exact shrink (b.2.1 s) z (fun k j => must b (p _ (fun _ w => w) k j))

theorem batch :
    (∃ u, Implements (attach R T J) init c u) ↔ Small R T J init c := by
  constructor
  · rintro ⟨u,b,h,r⟩ is m _
    refine ⟨u,b,h,?_⟩
    rintro s e t (v|⟨y,z,x,i,a,g⟩)
    · exact r _ _ _ (.inl v)
    exact r _ _ _ (.inr ⟨y,z,x,i,m _ a,g⟩)
  intro h
  apply Obligation.law.mpr
  refine ⟨?_,?_,space h⟩
  · intro s d t v
    obtain ⟨is,m,z,x⟩ := edge v
    obtain ⟨_,b⟩ := h is m (by omega)
    exact (Obligation.necessary b).1 s d t (x _ (fun _ b => b))
  intro s r k v
  obtain ⟨is,m,z,x⟩ := one v
  obtain ⟨_,b⟩ := h is m (by omega)
  exact (Obligation.necessary b).2.1 s r k (x _ (fun _ b => b))

#print axioms compact
#print axioms space
#print axioms batch
end ViewBatch
end Cache

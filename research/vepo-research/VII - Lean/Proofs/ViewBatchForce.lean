import ViewFirstCases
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

def attach (R : Moves O K E) (T : I → Moves O K E) (J : I → Prop) :=
  overlay R (fun s e t => ∃ i, J i ∧ T i s e t)

def Inside (J : I → Prop) (is : List I) := ∀ i, i∈is → J i

theorem edge (b : attach R T J s e t) :
    ∃ is : List I, Inside J is ∧ is.length≤1 ∧
      ∀ B, Inside B is → attach R T B s e t := by
  rcases b with b|⟨r,z,v,i,m,h⟩
  · exact ⟨[],by simp [Inside],by simp,fun _ _ => .inl b⟩
  exact ⟨[i],by simpa [Inside] using m,by simp,
    fun _ w => .inr ⟨r,z,v,i,w i (by simp),h⟩⟩

theorem one (b : Forced (attach R T J) s k) :
    ∃ is : List I, Inside J is ∧ is.length≤1 ∧
      ∀ B, Inside B is → Forced (attach R T B) s k := by
  induction b with
  | hit r =>
    obtain ⟨l,m,z,h⟩ := edge r
    exact ⟨l,m,z,fun B a => .hit (h B a)⟩
  | back r n _ ih =>
    rcases r with r|⟨rfl,_⟩
    · obtain ⟨l,m,z,h⟩ := ih
      exact ⟨l,m,z,fun B a => .back (.inl r) n (h B a)⟩
    exact ih

theorem many (b : ∀ k, k∈ks → Forced (attach R T J) s k) :
    ∃ is : List I, Inside J is ∧ is.length≤ks.length ∧
      ∀ B, Inside B is → ∀ k, k∈ks → Forced (attach R T B) s k := by
  induction ks with
  | nil => exact ⟨[],by simp [Inside],by simp,by simp⟩
  | cons k ks ih =>
    obtain ⟨l,m,z,h⟩ := one (b k (by simp))
    obtain ⟨r,v,u,p⟩ := ih (fun _ j => b _ (List.mem_cons_of_mem _ j))
    refine ⟨l++r,?_,by simp;omega,?_⟩
    · intro i a
      exact (List.mem_append.mp a).elim (m i) (v i)
    intro B a x w
    rcases List.mem_cons.mp w with rfl|w
    · exact h _ (fun i y => a i (List.mem_append.mpr (.inl y)))
    exact p _ (fun i y => a i (List.mem_append.mpr (.inr y))) _ w

#print axioms edge
#print axioms one
#print axioms many
end ViewBatch
end Cache

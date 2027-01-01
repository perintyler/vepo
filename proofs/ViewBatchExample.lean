import ViewBatchTrace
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

def room (n : Nat) : Cap Nat := ⟨n,n,fun _ => 1⟩

def get (i : Nat) : Event Nat Unit := (.ok i,false)
def road (n : Nat) := (List.range (n+1)).map get
def sourceOf (n : Nat) (q : List (Event Nat Unit)) := q=road n
def trips (n : Nat) (q : List (Event Nat Unit)) :=
  ∃ i, i≤n ∧ q=road n++[request i]

def keys (q : List (Event Nat Unit)) := q.filterMap fun x => x.1.toOption

def save (n : Nat) (l : List Nat) (v : View Nat Unit) :=
  (List.range (n+1)).filter (fun i => decide (i∈l ∧ i∈keys v.1))

theorem residentMem {i : Nat} {l : List Nat} {v : View Nat Unit} :
    i∈save n l v ↔ i≤n ∧ i∈l ∧ i∈keys v.1 := by
  simp [save,Nat.lt_succ_iff]

theorem budget {l : List Nat} (z : l.length≤n) (v : View Nat Unit) :
    Fits (room n) (save n l v) := by
  have h : (save n l v).Nodup := List.nodup_range.filter _
  have b := Nat.le_trans (h.length_le_of_subset
    (show save n l v ⊆ l from fun _ u => (residentMem.mp u).2.1)) z
  refine ⟨h,b,?_⟩
  have one (l : List Nat) : (l.map (fun _ => 1 : Nat → Nat)).sum=l.length := by
    induction l <;> simp_all [Nat.add_comm]
  simpa only [room,one] using b

theorem unmarked {x : Event Nat Unit} (v : x∈road n) : x.2=false := by
  obtain ⟨i,_,rfl⟩ := List.mem_map.mp v
  rfl

theorem basePolicy {l : List Nat} (z : l.length≤n) :
    Follows (sourceOf n) (observe id 0) id (room n) (save n l) := by
  refine ⟨fun _ _ => ?_,fun _ _ _ => budget z _,?_⟩
  · apply List.eq_nil_iff_forall_not_mem.mpr
    intro i h
    exact nomatch (residentMem.mp h).2.2
  intro q x y a
  have m : x ∈ road n := by rw [← show q++x::y=road n from a];simp
  constructor
  · have r := unmarked m
    obtain ⟨b,u⟩ := x
    change u=false at r
    subst u
    cases b <;> trivial
  intro i h
  obtain ⟨b,j,v⟩ := residentMem.mp h
  simp only [observe,List.map_append,List.map_cons,List.map_nil,keys,
    List.filterMap_append,List.mem_append] at v
  rcases v with v|v
  · exact .inl (residentMem.mpr ⟨b,j,v⟩)
  right
  cases g : (encode id x).1 <;> simp [g,Except.toOption] at v
  simp [v]

#print axioms residentMem
#print axioms budget
#print axioms unmarked
#print axioms basePolicy
end ViewBatch
end Cache

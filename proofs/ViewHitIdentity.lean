import ViewHitKey
import NumberDemand
namespace Cache
namespace ViewHit
open Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

variable {i : X}

def Closed (P Q : X → Prop) (f : X → K) :=
  ∀ x, Q x → ∀ y, P y → f y=f x → P x

theorem closed {P Q : X → Prop} (b : ∀ x, Q x → ∃ y, P y ∧ f y=f x) :
    Closed P Q f ↔ ∀ x, Q x → P x := by
  constructor
  · intro h x m
    obtain ⟨y,r,k⟩ := b x m
    exact h x m y r k
  exact fun h x m _ _ _ => h x m

theorem origin (a : Init L (old f d g₀) s)
    (p : Follows (union L A) (revised L f d g₀ s) f c u) :
    Closed (Acquired L) (Demand A) f ↔ ∀ x, Demand A x → Acquired L x :=
  closed (fun _ => prior a p)

theorem promoted (a : ViewReset.Supported L A f (d+1)) :
    Closed (Demand L) (Demand A) f ↔ ∀ x, Demand A x → Demand L x :=
  closed (fun _ => priorHit a)

theorem separate (h : Merges (union L A) f id) :
    Closed (Demand L) (Demand A) f := by
  intro x r y b e
  obtain ⟨q,t,u⟩ := r
  obtain ⟨m,k,v⟩ := b
  have w : y=x := h x ⟨q,t,.inr u⟩ y ⟨m,true,k,.inl v⟩ e
  exact w ▸ (show Demand L y from ⟨m,k,v⟩)

theorem sets (p : ViewReset.Supported (corpus ts) (corpus us) f (d+1)) :
    Closed (Demand (corpus ts)) (Demand (corpus us)) f ↔
    Numbering.hits us ⊆ Numbering.hits ts := by
  rw [promoted p]
  simp only [List.subset_def,Numbering.hit]

theorem anchors (a : w∈ts)
    (p : Can (corpus ts) (corpus us) f G w c (d+1))
    (h : Closed (Demand (corpus ts)) (Demand (corpus us)) f) :
    ∀ x, x∈Numbering.hits (ts++us) ↔ x∈Numbering.hits ts := by
  have b : ViewReset.Supported (corpus ts) (corpus us) f (d+1) :=
    fun q x t m => (ViewInterval.necessary (L:=corpus ts) a p).2 q x t (.inr m)
  have z := (sets b).mp h
  intro x
  have e : Numbering.hits (ts++us) = Numbering.hits ts ++ Numbering.hits us := by
    simp [Numbering.hits]
  rw [e,List.mem_append]
  exact ⟨fun m => m.elim id (fun r => z r),Or.inl⟩

#print axioms closed
#print axioms origin
#print axioms promoted
#print axioms separate
#print axioms sets
#print axioms anchors
end ViewHit
end Cache

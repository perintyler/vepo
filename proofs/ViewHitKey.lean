import ViewCoreCases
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

theorem prior (a : Init L (old f d g₀) s)
    (p : Follows (union L A) (revised L f d g₀ s) f c u)
    (h : Demand A i) : ∃ j, Acquired L j ∧ f j=f i := by
  obtain ⟨q,y,r⟩ := h
  let z := ((Except.ok i,true) : Event X E)
  let l := revised L f d g₀ s
  have b : Cold (Edges (union L A) l f) (Init (union L A) l) :=
    (Obligation.criterion.mp ⟨u,p⟩).2.1
  have e : Forced (Edges (union L A) l f) (l q (z::y)) (f i) :=
    .hit ⟨q,z,y,.inr r,rfl,rfl,rfl⟩
  obtain ⟨x,t,m,eqLabel⟩ := ViewReset.range a (observe f d q (z::y))
  have v : l x t=l q (z::y) := (original m).trans eqLabel
  obtain ⟨⟨j,flag⟩,w,k⟩ := (PastView.common b e).2 _ _ (.inl m) v
  obtain ⟨b₁,c₁,rfl⟩ := List.mem_iff_append.mp w
  cases j with
  | error => cases k
  | ok j =>
    exact ⟨j,⟨b₁,flag,c₁++t,by simpa using m⟩,Except.ok.inj k⟩

theorem priorHit (h : ViewReset.Supported L A f (d+1)) (r : Demand A i) :
    ∃ j, Demand L j ∧ f j=f i := by
  obtain ⟨q,y,m⟩ := r
  obtain ⟨b,t,v,e⟩ := h q (.ok i,true) y m rfl
  have z := congrArg Prod.snd e
  cases t with
  | nil => simp [observe] at z
  | cons x t =>
    have u := (List.cons.inj z).1
    obtain ⟨x,j⟩ := x
    cases x with
    | error => cases u
    | ok k =>
      change ((Except.ok (f k),j) : Event K E)=(.ok (f i),true) at u
      obtain ⟨w,rfl⟩ := Prod.mk.inj u
      exact ⟨k,⟨b,t,v⟩,Except.ok.inj w⟩

#print axioms prior
#print axioms priorHit
end ViewHit
end Cache

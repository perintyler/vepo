import ViewSplitRoom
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

variable {a i j : X}

def before (E : Type) (a i : X) : List (Event X E) := [(.ok a,false),(.ok i,false)]
def path (E : Type) (a i : X) := before E a i ++ [(.ok a,true)]
def one (E : Type) (a i : X) (v : List (Event X E)) := v=path E a i

theorem lastHit (h : one E a i (q++x::y)) (b : x.2=true) :
    q=before E a i ∧ x=(.ok a,true) ∧ y=[] := by
  unfold one path before at h
  cases q with
  | nil => simp at h; simp [h.1] at b
  | cons u q =>
    cases q with
    | nil => simp at h; simp [h.2.1] at b
    | cons t q =>
      cases q with
      | nil => simp at h; simp [before,h]
      | cons => simp at h

theorem lastEither (h : union (one E a i) (one E a j) (q++x::y)) (b : x.2=true) :
    (q=before E a i ∨ q=before E a j) ∧ x=(.ok a,true) ∧ y=[] := by
  rcases h with h|h
  · exact ⟨.inl (lastHit h b).1,(lastHit h b).2⟩
  exact ⟨.inr (lastHit h b).1,(lastHit h b).2⟩

theorem samePath (e : f i=f j) :
    ViewReset.Supported (one E a i) (union (one E a i) (one E a j)) f d := by
  intro q x y m b
  obtain ⟨h,rfl,rfl⟩ := lastEither m b
  refine ⟨before E a i,[(.ok a,true)],rfl,?_⟩
  rcases h with rfl|rfl <;> simp [observe,before,encode,e]

theorem serves (e : f i=f j) (b : Fits c [f a]) :
    Can (one E a i) (one E a j) f (fun _ => id) (path E a i) c d := by
  have h : Covers (union (one E a i) (one E a j)) f (fun k => k=f a) := by
    rintro z ⟨q,y,m⟩
    have v := (lastEither (x:=(.ok z,true)) m rfl).2.1
    simp at v
    rw [v]
  apply (roomLaw (L:=one E a i) (w:=path E a i) rfl (within (D:=fun k => k=f a) b (by simp)) h).mpr
  refine ⟨?_,samePath e⟩
  rintro q ⟨z,t⟩ y m
  cases t
  · cases z <;> trivial
  obtain ⟨g,u,_⟩ := lastEither m rfl
  cases u
  rcases g with rfl|rfl <;> simp [before,Hit,Residence.used,encode,Except.toOption]

theorem forces (h : ViewFirst.Possible (one E a i) (one E a j) f (path E a i) c) :
    f i=f j := by
  obtain ⟨d,p⟩ := h
  obtain ⟨u,t,z,r⟩ := (ViewInterval.necessary (L:=one E a i) rfl p).2 (before E a j)
    (.ok a,true) [] (.inr rfl) rfl
  have eq := congrArg Prod.fst r
  have size := congrArg List.length eq
  simp [observe,before] at size
  have len : u=before E a i := by
    have g := congrArg (List.take 2) (show u++t=path E a i from z)
    rw [List.take_append_of_le_length (by omega),List.take_of_length_le (by omega)] at g
    exact g
  simpa [observe,len,before,encode] using eq

#print axioms lastHit
#print axioms lastEither
#print axioms samePath
#print axioms serves
#print axioms forces
end ViewSplit
end Cache

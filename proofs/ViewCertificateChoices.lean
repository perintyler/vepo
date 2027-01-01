import ViewCertificateCatalog
namespace Cache
namespace ViewCertificate
open ViewMerge ViewBundle ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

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

variable {xs ys : List X} {ok : X → Bool}

def choices : Nat → List X → List (List X)
  | 0,_ => [[]]
  | _+1,[] => [[]]
  | n+1,x::t => choices (n+1) t ++ (choices n t).map (x :: ·)

theorem listed {n : Nat} : l∈choices n xs ↔ l.Sublist xs ∧ l.length≤n := by
  induction xs generalizing l n with
  | nil => cases n <;> cases l <;> simp [choices]
  | cons x xs ih =>
    cases n with
    | zero => cases l <;> simp [choices]
    | succ n =>
      simp only [choices,List.mem_append,List.mem_map,ih]
      constructor
      · rintro (⟨h,b⟩|⟨t,⟨h,b⟩,rfl⟩)
        · exact ⟨h.cons _,b⟩
        exact ⟨h.cons_cons _,by simpa⟩
      rintro ⟨h,b⟩
      cases h with
      | cons _ h => exact .inl ⟨h,b⟩
      | cons_cons _ h => exact .inr ⟨_,⟨h,by simpa using b⟩,rfl⟩

variable [DecidableEq K]

def fitsKeys (f : X → K) (c : Cap K) (l : List X) :=
  fitsTest c (distinctList (l.map f))

theorem fitsIff : fitsKeys f c l=true ↔ Fits c (pack f l) := by
  have e : Fits c (distinctList (l.map f)) ↔ Fits c (pack f l) := by
    constructor
    · intro h
      exact shrink h (distinct ..) (fun _ v => members.mpr (List.mem_map.mpr (Cache.mem.mp v)))
    intro h
    exact shrink h (Holding.unique _) (fun _ v => Cache.mem.mpr (List.mem_map.mp (members.mp v)))
  rw [← e,fitsKeys,fitsTest,decide_eq_true_eq]
  exact ⟨fun h => ⟨Holding.unique _,h⟩,fun h => h.2⟩

variable [DecidableEq J]

def excess (xs : List X) (f : X → K) (c : Cap K) (fine : X → J) (cap : Cap J) :=
  (choices (min c.entries (cap.entries+1)) xs).find? fun l =>
    fitsKeys f c l && !(fitsKeys fine cap l)

theorem failure (r : excess (catalog xs ok f c fine) f c fine cap=some l) :
    Valid (AllowedHit ok) f c fine cap (.load l) := by
  unfold excess at r
  have v := (listed.mp (List.mem_of_find?_eq_some r)).1
  have h := List.find?_some r
  refine ⟨fun _ m => (active (v.subset m)).1,?_⟩
  obtain ⟨b,n⟩ := Bool.and_eq_true_iff.mp h
  exact ⟨fitsIff.mp b,fun m => by simp [fitsIff.mpr m] at n⟩

theorem check (h : excess xs f c fine cap=none) (s : l.Sublist xs)
    (b : l.length≤min c.entries (cap.entries+1)) (z : Fits c (pack f l)) :
    Fits cap (pack fine l) := by
  unfold excess at h
  have u := List.find?_eq_none.mp h l (listed.mpr ⟨s,b⟩)
  by_cases v : fitsKeys fine cap l=true
  · exact fitsIff.mp v
  exact False.elim (u (by simp [fitsIff.mpr z,v]))

#print axioms listed
#print axioms fitsIff
#print axioms failure
#print axioms check
end ViewCertificate
end Cache

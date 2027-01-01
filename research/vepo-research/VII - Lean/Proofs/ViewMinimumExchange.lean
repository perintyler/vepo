import ViewMinimumSplit
namespace Cache
namespace ViewMinimum
open ViewProbes ViewSample ViewCertificate ViewMerge ViewBundle ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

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

variable {bs : List X}

variable [DecidableEq K] [DecidableEq J]


theorem merge (r : Reaches ys ok f) (g : Coarsens f fine) (m : i∈ys) (n : j∈ys)
    (e : f i≠f j) (z : fine i=fine j) : Adequate ys ok f fine :=
  ⟨r,fun _ _ => ⟨g,fun v => (e (agree v m n z)).elim⟩⟩

theorem baseOnly (b : Basis bs ok f) (h : Reaches xs ok f) (a : Adequate bs ok f fine) :
    Exchange bs xs ok f fine :=
  ⟨[],by simp,by simp,by simpa using bound b h,by simpa⟩

theorem oneMerge (b : Basis bs ok f) (h : Reaches xs ok f) (g : Coarsens f fine)
    (n : j∈xs) (e : f i≠f j) (z : fine i=fine j) (u : ok i=true) :
    Exchange bs xs ok f fine := by
  obtain ⟨a,k,_,w⟩ := b.1 i u
  cases v : ok j
  · have len := Nat.lt_of_le_of_lt (lower b h) (skipped n v)
    exact ⟨[j],by simpa,by simp,by simpa using (show bs.length+1≤xs.length from len),
      ViewMinimum.merge (keep b [j]) g (List.mem_append_left _ k) (by simp : j∈bs++[j])
        (fun t => e (w.symm.trans t)) ((g a i w).trans z)⟩
  obtain ⟨d,l,_,t⟩ := b.1 j v
  exact baseOnly b h (ViewMinimum.merge b.1 g k l
    (fun s => e (w.symm.trans (s.trans t))) ((g a i w).trans (z.trans (g d j t).symm)))

theorem fromMerge (b : Basis bs ok f) (h : Reaches xs ok f) (g : Coarsens f fine)
    (m : i∈xs) (n : j∈xs) (e : f i≠f j) (z : fine i=fine j) :
    Exchange bs xs ok f fine := by
  cases u : ok i
  · cases v : ok j
    · have len := two b h m n u v (fun r => e (congrArg f r))
      exact ⟨[i,j],by simp [m,n],by simp,by simpa using len,
        ViewMinimum.merge (keep b [i,j]) g (by simp) (by simp) e z⟩
    exact oneMerge b h g m (Ne.symm e) z.symm v
  exact oneMerge b h g n e z u

theorem exchange (b : Basis bs ok f) (p : Adequate xs ok f fine) :
    Exchange bs xs ok f fine := by
  by_cases t : ∃ x, ok x=true
  · cases v : mismatch xs f fine with
    | some pair =>
      obtain ⟨i,j⟩ := pair
      obtain ⟨m,n,e,z⟩ := witness v
      exact fromSplit b p.1 m n e z
    | none =>
      obtain ⟨g,h⟩ := p.2 t v
      cases u : mismatch xs fine f with
      | none => exact baseOnly b p.1 ⟨b.1,fun _ _ => ⟨g,fun _ => h u⟩⟩
      | some pair =>
        obtain ⟨i,j⟩ := pair
        obtain ⟨m,n,z,e⟩ := witness u
        exact fromMerge b p.1 g m n e z
  exact baseOnly b p.1 ⟨b.1,fun m => (t m).elim⟩

#print axioms merge
#print axioms baseOnly
#print axioms oneMerge
#print axioms fromMerge
#print axioms exchange
end ViewMinimum
end Cache

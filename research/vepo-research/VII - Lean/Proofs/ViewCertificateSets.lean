import ViewCertificateChoices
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

variable [DecidableEq K] [DecidableEq J]

theorem sets (cov : Complete xs) (ref : Coarsens fine f)
    (h : excess (catalog xs ok f c fine) f c fine cap=none) :
    ViewBundle.Short (AllowedHit ok) f c fine cap := by
  intro l t nd b z
  let all := catalog xs ok f c fine
  let p := all.filter fun x => decide (fine x∈l.map fine)
  have sub : p.Sublist all := List.filter_sublist
  have below : p.map fine ⊆ l.map fine := by
    intro k r
    obtain ⟨x,m,rfl⟩ := List.mem_map.mp r
    exact of_decide_eq_true (List.mem_filter.mp m).2
  have top : l.map fine ⊆ p.map fine := by
    intro k r
    obtain ⟨x,m,rfl⟩ := List.mem_map.mp r
    have fit : Fits c [f x] :=
      shrink z (by simp) (by simpa using (show f x∈l.map f from List.mem_map_of_mem m))
    have v : fine x∈all.map fine := covers (a:=x) cov ⟨t x m,fit⟩
    obtain ⟨y,g,e⟩ := List.mem_map.mp v
    exact List.mem_map.mpr ⟨y,List.mem_filter.mpr ⟨g,decide_eq_true (e.symm ▸ r)⟩,e⟩
  have len : p.length≤l.length := by
    have u : (all.map fine).Nodup := uniqueKeys ..
    simpa using ((sub.map fine).nodup u).length_le_of_subset below
  have fit : Fits c (pack f p) := by
    apply shrink z (distinct ..)
    intro k r
    obtain ⟨x,m,rfl⟩ := Cache.mem.mp r
    obtain ⟨y,v,e⟩ := List.mem_map.mp (below (List.mem_map_of_mem m))
    exact List.mem_map.mpr ⟨y,v,ref _ _ e⟩
  exact shrink (ViewCertificate.check h sub (Nat.le_trans len b) fit) nd
    (fun _ v => Cache.mem.mpr (List.mem_map.mp (top v)))

#print axioms sets
end ViewCertificate
end Cache

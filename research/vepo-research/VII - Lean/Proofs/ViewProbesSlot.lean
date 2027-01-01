import ViewSampleLaw
namespace Cache
namespace ViewProbes
open ViewSample ViewCertificate ViewMerge ViewBundle ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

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

def Tiny (c : Cap K) :=
  c.entries=1 ∧ c.bytes=1 ∧ ∀ k, c.weight k=1 ∨ c.weight k=2

def deny (K : Type) : Cap K := ⟨1,1,fun _ => 2⟩

theorem denied (x : K) : ¬ Fits (deny K) [x] := by simp [Fits,deny]

theorem okSlot (K : Type) : Tiny (slot K) := by simp [Tiny,slot]

theorem okDeny (K : Type) : Tiny (deny K) := by simp [Tiny,deny]

variable [DecidableEq K] [DecidableEq J]

def onlyKey (k : K) : Cap K := ⟨1,1,fun x => if x=k then 1 else 2⟩

omit [DecidableEq J] in
theorem cheap {v : K} : Fits (onlyKey k) [v] ↔ v=k := by
  by_cases e : v=k <;> simp [Fits,onlyKey,e]

omit [DecidableEq J] in
theorem okOnly (k : K) : Tiny (onlyKey k) := by
  refine ⟨rfl,rfl,fun x => ?_⟩
  by_cases h : x=k <;> simp [onlyKey,h]

omit [DecidableEq K] in
theorem sampled (m : a∈catalog xs ok f c fine) : a∈xs :=
  (List.mem_filter.mp (included _ _ m)).1

theorem agree (h : mismatch xs f fine=none) (t : i∈xs) (u : j∈xs) (e : f i=f j) :
    fine i=fine j := by
  unfold mismatch at h
  have b : (i,j)∈pairs xs := List.mem_flatMap.mpr ⟨i,t,List.mem_map.mpr ⟨j,u,rfl⟩⟩
  exact Classical.byContradiction fun z => List.find?_eq_none.mp h _ b (decide_eq_true ⟨e,z⟩)

theorem single (h : mismatch xs f fine=none) (k : K) :
    scan xs ok f (onlyKey k) fine (slot J)=none := by
  apply spare h
  by_cases z : ∃ a, a∈catalog xs ok f (onlyKey k) fine
  · obtain ⟨a,m⟩ := z
    apply shrink (show Fits (slot J) [fine a] by simp [Fits,slot]) (distinct ..)
    intro j v
    obtain ⟨x,g,rfl⟩ := Cache.mem.mp v
    exact List.mem_singleton.mpr (agree h (sampled g) (sampled m)
      ((cheap.mp (active g).2).trans (cheap.mp (active m).2).symm))
  have v : catalog xs ok f (onlyKey k) fine=[] :=
    List.eq_nil_iff_forall_not_mem.mpr fun x m => z ⟨x,m⟩
  simp [v,pack,Fits]

#print axioms denied
#print axioms okSlot
#print axioms okDeny
#print axioms cheap
#print axioms okOnly
#print axioms sampled
#print axioms agree
#print axioms single
end ViewProbes
end Cache

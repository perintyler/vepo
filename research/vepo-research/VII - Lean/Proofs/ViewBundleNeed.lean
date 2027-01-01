import ViewBundleProbe
namespace Cache
namespace ViewBundle
open ViewSplit ViewRefine Recode ViewCore ViewBatch ViewFirst ViewShared ViewInterval ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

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

def line (E : Type) (l : List X) (q : List (Event X E)) := q=requests E false l

def member (E : Type) (l : List X) (_ : List (Event X E)) (i : X) := i∈l

theorem quietLine : Silent (line E l) := by
  intro q m x b
  rw [show q=requests E false l from m] at b
  obtain ⟨_,_,rfl⟩ := List.mem_map.mp b
  rfl

theorem supplied {i : X} (m : i∈l) :
    f i∈Residence.used ((requests E false l).map (encode f)) := by
  apply List.mem_filterMap.mpr
  exact ⟨encode f (.ok i,false),List.mem_map_of_mem (List.mem_map_of_mem m),rfl⟩

theorem initial (a : Fits c (pack f l)) :
    Can (line E l) (probes (line E l) (member E l)) f (fun _ => id)
      (requests E false l) c 0 := by
  have m : line E l (requests E false l) := rfl
  have h : Covers (union (line E l) (probes (line E l) (member E l))) f
      (fun k => k∈pack f l) := by
    intro i v
    exact Cache.mem.mpr ⟨i,restrictTargets (T:=fun x => x∈l) quietLine
      (R:=member E l) (fun _ _ b => b) i v,rfl⟩
  apply (roomLaw m (within (D:=fun k => k∈pack f l) a (fun _ r => r)) h).mpr
  refine ⟨?_,supported quietLine⟩
  intro q x y u
  cases b : x.2
  · obtain ⟨r,t⟩ := x
    change t=false at b
    subst t
    cases r <;> trivial
  obtain ⟨z,i,v,rfl,_⟩ := source quietLine u b
  rw [show q=requests E false l from z]
  exact supplied v

theorem test (p : ViewFirst.Possible (line E l) (probes (line E l) (member E l))
    f (requests E false l) c) : Fits c (pack f l) := by
  have m : line E l (requests E false l) := rfl
  obtain ⟨u,b,k⟩ := ViewBundle.common quietLine m p
  apply shrink b (distinct ..)
  intro j v
  obtain ⟨i,z,rfl⟩ := Cache.mem.mp v
  exact k _ i m z rfl

theorem need (p : PreservesAt E T f c fine cap 0) : Bundles T f c fine cap := by
  intro l t a
  have m : line E l (requests E false l) := rfl
  have r := restrictTargets (L:=line E l) quietLine (R:=member E l)
    (fun _ i v => t i v)
  exact test (p _ _ _ m r (initial a))

#print axioms quietLine
#print axioms supplied
#print axioms initial
#print axioms need
#print axioms test
end ViewBundle
end Cache

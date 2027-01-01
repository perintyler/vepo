import ViewSplitKeep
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

variable {D : K → Prop}

def Covers (L : List (Event X E) → Prop) (f : X → K) (D : K → Prop) :=
  ∀ x, Demand L x → D (f x)

def Space (L : List (Event X E) → Prop) (f : X → K) (c : Cap K) (D : K → Prop) :=
  ∀ q y, L (q++y) → Fits c (retain D (observe f 0 q y))

theorem serve (b : Ready L f) (h : Covers L f D) (m : L (q++x::y)) :
    Hit (retain D (observe f d q (x::y))) (encode f x) := by
  have u := b _ _ _ m
  obtain ⟨r,v⟩ := x
  cases v <;> cases r
  · trivial
  · trivial
  · exact u
  exact retained.mpr ⟨u,h _ ⟨_,_,m⟩⟩

theorem roomLaw (a : L w) (s : Space L f c D) (h : Covers (union L A) f D) :
    Can L A f (fun _ => id) w c d ↔
      Ready (union L A) f ∧ ViewReset.Supported L (union L A) f d := by
  constructor
  · intro z
    exact ⟨prior z.choose_spec,(ViewInterval.necessary a z).2⟩
  rintro ⟨b,v⟩
  refine ⟨retain D,ViewReset.extend (g₀:=id) (s:=observe f d [] w) ⟨w,a,rfl⟩
    ⟨fun _ _ => rfl,fun _ _ m => s _ _ m,fun q x y m =>
      ⟨serve b h (.inl m),transition D⟩⟩ ?_⟩
  intro q x y m
  by_cases z : x.2=true
  · unfold revised old
    rw [ViewReset.used (v _ _ _ m z)]
    exact serve b h m
  obtain ⟨r,v⟩ := x
  cases v <;> cases r <;> first | trivial | exact (z rfl).elim

theorem within {l : List K} (b : Fits c l) (g : ∀ k, D k → k∈l) : Space L f c D := by
  intro q y _
  exact shrink b (distinct ..) (fun k h => g k (retained.mp h).2)

theorem someRoom (a : L w) (s : Space L f c D) (h : Covers (union L A) f D) :
    ViewFirst.Possible L A f w c ↔
      Ready (union L A) f ∧ ViewReset.Supported L (union L A) f 0 := by
  refine ⟨?_,fun t => ⟨0,(roomLaw a s h).mpr t⟩⟩
  rintro ⟨d,z⟩
  have r := (roomLaw a s h).mp z
  exact ⟨r.1,down (Nat.zero_le _) r.2⟩

#print axioms serve
#print axioms roomLaw
#print axioms within
#print axioms someRoom
end ViewSplit
end Cache

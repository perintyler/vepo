import ViewSplitTransfer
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

variable {T : X → Prop}

def Targets (L : List (Event X E) → Prop) (T : X → Prop) :=
  ∀ x, Demand L x → T x

def PreservesAt (E : Type) (T : X → Prop) (f : X → K) (c : Cap K)
    (fine : X → J) (cap : Cap J) (d : Nat) :=
  ∀ (L A : List (Event X E) → Prop) w, L w → Targets (union L A) T →
    Can L A f (fun _ => id) w c d → ViewFirst.Possible L A fine w cap

def PreservesEach (E : Type) (T : X → Prop) (f : X → K) (c : Cap K)
    (fine : X → J) (cap : Cap J) :=
  ∀ (L A : List (Event X E) → Prop) w, L w → Targets (union L A) T →
    ∀ d, Can L A f (fun _ => id) w c d → Can L A fine (fun _ => id) w cap d

def NoSplit (T : X → Prop) (f : X → K) (c : Cap K) (fine : X → J) :=
  (∃ a, T a ∧ Fits c [f a]) → Coarsens f fine

theorem obstruction (p : PreservesAt E T f c fine cap d) : NoSplit T f c fine := by
  rintro ⟨a,t,b⟩ i j e
  have z : Targets (union (one E a i) (one E a j)) T := by
    rintro x ⟨q,y,m⟩
    have u := (lastEither (x:=(.ok x,true)) m rfl).2.1
    simp at u
    exact u.symm ▸ t
  exact forces (p _ _ (path E a i) rfl z (serves e b))

def Upgrade (T : X → Prop) (f : X → K) (c : Cap K) (fine : X → J) (cap : Cap J) :=
  c.entries≤cap.entries ∧ c.bytes≤cap.bytes ∧
    ∀ a, T a → Fits c [f a] → cap.weight (fine a)≤c.weight (f a)

theorem sufficient (ref : Coarsens fine f) (u : Upgrade T f c fine cap)
    (ns : NoSplit T f c fine) : PreservesEach E T f c fine cap := by
  intro L A w a t d p
  by_cases b : ∃ x, Demand (union L A) x
  · obtain ⟨x,r⟩ := b
    have h := ns ⟨x,t x r,paid p r⟩
    obtain ⟨v,e⟩ := factor x ref
    obtain ⟨z,g⟩ := factor x h
    have m : Compatible (union L A) f fine c cap :=
      ⟨fun i _ j _ k => h j i k,u.1,u.2.1,fun i m => u.2.2 i (t i m) (paid p m)⟩
    exact (ViewRefine.law a (compose (proj:=v) (fun i _ => e i)) m p).mpr
      (falls (compose (proj:=z) (fun i _ => g i)) (ViewInterval.necessary a p).2)
  exact idle a p b

theorem law (ref : Coarsens fine f) (u : Upgrade T f c fine cap) (d : Nat) :
    (PreservesAt E T f c fine cap d ↔ NoSplit T f c fine) ∧
    (PreservesEach E T f c fine cap ↔ NoSplit T f c fine) := by
  exact ⟨⟨obstruction,fun ns L A w a t p => ⟨d,sufficient ref u ns L A w a t d p⟩⟩,
    ⟨fun b => obstruction (E:=E) (cap:=cap) (d:=d)
      (fun L A w a t p => ⟨d,b L A w a t d p⟩),sufficient ref u⟩⟩

theorem anyLaw (ref : Coarsens fine f) (u : Upgrade T f c fine cap) :
    (∀ (L A : List (Event X E) → Prop) w, L w → Targets (union L A) T →
      ViewFirst.Possible L A f w c → ViewFirst.Possible L A fine w cap) ↔
    NoSplit T f c fine := by
  constructor
  · intro h
    exact obstruction (E:=E) (cap:=cap) (d:=0) (fun L A w a t p => h L A w a t ⟨0,p⟩)
  rintro ns L A w a t ⟨d,p⟩
  exact ⟨d,sufficient ref u ns L A w a t d p⟩

#print axioms obstruction
#print axioms sufficient
#print axioms law
#print axioms anyLaw
end ViewSplit
end Cache

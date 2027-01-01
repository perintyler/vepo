import ViewDepth
namespace Cache
namespace ViewInterval
open ViewLoop ViewIndex ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

variable {m n : Nat} {w : List (Event X E)}
  {G : Nat → View K E → O}

def NoGaps (P : Nat → Prop) :=
  ∀ i j k, i≤j → j≤k → P i → P k → P j

theorem preserve (a : L w) (b : NoGaps (Base L f G c)) :
    NoGaps (Can L A f G w c) := by
  intro i j k ij jk p r
  cases j with
  | zero =>
    obtain rfl : i=0 := Nat.eq_zero_of_le_zero ij
    exact p
  | succ d =>
    have t := necessary a r
    exact (positive a).mpr ⟨b i _ k ij jk (necessary a p).1 t.1,down jk t.2⟩

theorem unchanged (a : L w) :
    Can L L f G w c d ↔ Base L f G c d := by
  apply exists_congr
  intro u
  exact bypass (fun _ m => .inl m) ⟨w,a,rfl⟩ (fun _ _ _ m _ => m.elim id id)

theorem characterization (a : L w) :
    (∀ A, NoGaps (Can L A f G w c)) ↔ NoGaps (Base L f G c) := by
  refine ⟨?_,fun b _ => preserve a b⟩
  intro h i j k u v p r
  exact (unchanged a).mp (h L i j k u v ((unchanged a).mpr p) ((unchanged a).mpr r))

theorem interval (a : L w) : NoGaps (Can L A f (fun _ => id) w c) :=
  preserve a (fun _ _ _ z _ p _ => up z p)

#print axioms preserve
#print axioms unchanged
#print axioms characterization
#print axioms interval
end ViewInterval
end Cache

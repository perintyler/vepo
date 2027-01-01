import ViewResetLabel
namespace Cache
namespace ViewReset
open SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

theorem start (p : known L f d (observe f d [] y)) : Init L (old f d g₀) (old f d g₀ [] y) := by
  obtain ⟨a,b,m,e⟩ := p
  have z := congrArg Prod.fst e
  simp [observe] at z
  subst a
  exact ⟨b,m,congrArg g₀ e⟩

theorem beforeView {a b : List (Event X E)} {z : Event X E}
    (h : observe f d (a++[z]) b=observe f d (q++[x]) y) :
    observe f d a (z::b)=observe f d q (x::y) ∧ encode f z=encode f x := by
  have t := congrArg Prod.fst h
  simp only [observe,List.map_append,List.map_cons,List.map_nil] at t
  have u := List.append_inj_left' t rfl
  have w := List.append_inj_right' t rfl
  have r := (List.cons.inj w).1
  refine ⟨?_,r⟩
  have e := congrArg Prod.snd h
  simp only [observe] at e
  cases d with
  | zero => simp [observe,u]
  | succ d =>
    have j := congrArg (List.take d) e
    simp only [List.take_take,Nat.min_eq_left (Nat.le_succ d)] at j
    simp [observe,u,r,j]

theorem prev (p : known L f d (observe f d (q++[x]) y)) :
    ∃ a z b, L (a++z::b) ∧ observe f d a (z::b)=observe f d q (x::y) ∧
      encode f z=encode f x ∧ observe f d (a++[z]) b=observe f d (q++[x]) y := by
  obtain ⟨r,b,m,e⟩ := p
  rw [← List.reverse_reverse r] at m e
  generalize r.reverse=l at m e
  cases l with
  | nil =>
    have z := congrArg Prod.fst e
    simp [observe] at z
  | cons z l =>
    rw [List.reverse_cons] at e m
    obtain ⟨v,w⟩ := beforeView e
    exact ⟨l.reverse,z,b,by simpa using m,v,w,e⟩

#print axioms start
#print axioms beforeView
#print axioms prev
end ViewReset
end Cache

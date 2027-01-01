import ViewResetZero
namespace Cache
namespace ViewIndex
open ViewReset SingletonTrace Residence Causal Preview Belief Obligation Holding BudgetOrder Compile BudgetCompare

variable {X E O U K : Type} {L : List (Event X E) → Prop} {P : Except E X → Prop}
  {g : Label X E O} {h : Label X E U} {f : X → K} {c : Cap K}
  {s t : O} {e : Event K E} {k : K} {r : Except E X}

variable {d : Nat} {q y : List (Event X E)} {x : Event X E}
  {g₀ : View K E → O} {A : List (Event X E) → Prop}
  {u : O → List K} {v : View K E}

variable {ts us : List (List (Event X E))}

def cuts (ts : List (List (Event X E))) (g : Label X E O) (f : X → K) :=
  Compile.initial ts g ++ (Compile.graph ts g f).map Arc.target

theorem listed : s∈cuts ts g f ↔ Seen (corpus ts) g s := by
  rw [cuts,List.mem_append,List.mem_map]
  constructor
  · rintro (m|⟨⟨b,a,t⟩,u,rfl⟩)
    · obtain ⟨y,h,rfl⟩ := List.mem_map.mp m
      exact ⟨[],y,h,rfl⟩
    have z : relation (Compile.graph ts g f) b a t := u
    rw [Compile.edges] at z
    obtain ⟨q,x,y,p,_,_,rfl⟩ := z
    exact ⟨q++[x],y,by simpa,rfl⟩
  rintro ⟨q,y,p,rfl⟩
  rw [← List.reverse_reverse q] at p ⊢
  generalize q.reverse=l at p ⊢
  cases l with
  | nil => exact .inl (List.mem_map_of_mem (f:=g []) (show y∈ts from p))
  | cons x l =>
    rw [List.reverse_cons] at p ⊢
    have w : Edges (corpus ts) g f (g l.reverse (x::y)) (encode f x) (g (l.reverse++[x]) y) :=
      ⟨l.reverse,x,y,by simpa using p,rfl,rfl,rfl⟩
    rw [← Compile.edges] at w
    exact .inr ⟨_,w,rfl⟩

def index (ts : List (List (Event X E))) (f : X → K) (d : Nat) :=
  cuts ts (observe f d) f

theorem lookup : v∈index ts f d ↔ known (corpus ts) f d v := listed

#print axioms listed
#print axioms lookup
end ViewIndex
end Cache

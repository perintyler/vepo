import WalkSheet
namespace Envelope
namespace AuditWalk
variable {es : Edges} {D : Labels} {x y z a b c n m k : Nat} {w : Word}

def edge (D : Labels) (u : Nat × Nat) :=
  match D u.1 with
  | none => true
  | some n => (D u.2).any (fun m => decide (m≤n+1))

def incoming (D : Labels) (es : Edges) (z n : Nat) :=
  es.any fun u => u.2==z && (D u.1).any (fun m => decide (m<n))

def check (es : Edges) (x : Nat) (ds : Sheet) :=
  let d := labels ds
  d x == some 0 && es.all (edge d) &&
    ds.all (fun u => d u.1 == some u.2 && (u.1==x || incoming d es u.1 u.2))

theorem anyLabel {u : Option Nat} {p : Nat → Bool} :
    u.any p=true ↔ ∃ m, u=some m ∧ p m=true := by
  cases u <;> simp

theorem edgeLaw : es.all (edge D)=true ↔ Closed es D := by
  rw [List.all_eq_true]
  constructor
  · intro p y z e n u
    have h := p (y,z) e
    simpa [edge,u,anyLabel] using h
  rintro p ⟨y,z⟩ e
  cases t : D y with
  | none => simp [edge,t]
  | some n => simpa [edge,t,anyLabel] using p y z e n t

theorem incomingLaw : incoming D es z n=true ↔ ∃ y m, (y,z)∈es ∧ D y=some m ∧ m<n := by
  simp only [incoming,List.any_eq_true,Prod.exists,Bool.and_eq_true,beq_iff_eq,
    anyLabel,decide_eq_true_eq]
  constructor
  · rintro ⟨y,_,t,rfl,m,e,b⟩
    exact ⟨y,m,t,e,b⟩
  rintro ⟨y,m,t,e,b⟩
  exact ⟨y,z,t,rfl,m,e,b⟩

theorem checkLaw {ds : Sheet} : check es x ds=true ↔ Lists es x ds := by
  rw [spec]
  simp only [check,Bool.and_eq_true,beq_iff_eq,edgeLaw]
  simp only [List.all_eq_true,Bool.and_eq_true,beq_iff_eq,
    Bool.or_eq_true,incomingLaw]
  constructor
  · rintro ⟨⟨a,b⟩,v⟩
    refine ⟨fun y n m => (v (y,n) m).1,a,b,?_⟩
    intro y n m ne
    exact ((v (y,n) (member m)).2).resolve_left ne
  rintro ⟨u,a,b,d⟩
  refine ⟨⟨a,b⟩,?_⟩
  rintro ⟨y,n⟩ m
  refine ⟨u _ _ m,?_⟩
  by_cases p : y=x
  · exact .inl p
  exact .inr (d _ _ (u _ _ m) p)

#print axioms checkLaw
end AuditWalk
end Envelope

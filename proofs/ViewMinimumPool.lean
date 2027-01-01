import ViewMinimumExchange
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

variable {test : List X → Bool} {pool : List (List X)} {start : List X}

def pick (test : List X → Bool) (start : List X) : List (List X) → List X
  | [] => start
  | l::ls =>
    let v := pick test start ls
    if l.length<v.length ∧ test l=true then l else v

theorem chosen (h : test start=true) :
    test (pick test start pool)=true ∧
    (pick test start pool=start ∨ pick test start pool∈pool) := by
  induction pool with
  | nil => exact ⟨h,.inl rfl⟩
  | cons l ls ih =>
    simp only [pick]
    split
    · next m => exact ⟨m.2,.inr (List.mem_cons_self ..)⟩
    exact ⟨ih.1,ih.2.imp_right (.tail l)⟩

theorem least (h : l∈pool) (b : test l=true) :
    (pick test start pool).length≤l.length := by
  induction pool with
  | nil => cases h
  | cons y ys ih =>
    simp only [pick]
    rcases List.mem_cons.mp h with rfl|v
    · split
      · exact Nat.le_refl _
      next u => exact Nat.le_of_not_gt fun z => u ⟨z,b⟩
    have s := ih v
    split
    · next u => exact Nat.le_trans (Nat.le_of_lt u.1) s
    exact s

def extras (ys : List X) :=
  []::((ys.map fun x => [x]) ++ (pairs ys).map fun p => [p.1,p.2])

theorem candidates : l∈extras ys ↔ l⊆ys ∧ l.length≤2 := by
  simp only [extras,List.mem_cons,List.mem_append,List.mem_map]
  constructor
  · rintro (rfl|⟨x,m,rfl⟩|⟨⟨i,j⟩,p,rfl⟩)
    · simp
    · simp [m]
    obtain ⟨a,m,v⟩ := List.mem_flatMap.mp p
    obtain ⟨b,n,z⟩ := List.mem_map.mp v
    cases z
    simp [m,n]
  rintro ⟨m,h⟩
  match l with
  | [] => exact .inl rfl
  | [a] => exact .inr (.inl ⟨a,m (by simp),rfl⟩)
  | [a,b] => exact .inr (.inr ⟨(a,b),List.mem_flatMap.mpr
      ⟨a,m (by simp),List.mem_map.mpr ⟨b,m (by simp),rfl⟩⟩,rfl⟩)
  | _::_::_::_ => simp at h

theorem size (ys : List X) : (extras ys).length=1+ys.length+ys.length*ys.length := by
  have s (l : List X) :
      (l.flatMap (fun x => ys.map fun y => (x,y))).length=l.length*ys.length := by
    induction l with
    | nil => simp
    | cons a l ih => simp [Nat.add_mul,ih,Nat.add_comm]
  simp only [extras,pairs,List.length_cons,List.length_append,List.length_map,s]
  omega

#print axioms chosen
#print axioms least
#print axioms candidates
#print axioms size
end ViewMinimum
end Cache

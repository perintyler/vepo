import Observer
namespace Envelope
namespace Walks
abbrev Parents := Nat → List Nat
def dag (N : Nat) (p : Parents) : Extension := ⟨fun x => x < N,p⟩
def none : Row := fun _ _ _ => False
def graph (N : Nat) (p : Parents) : Row := Path (dag N p) none

def walks (p : Parents) : Nat → Nat → List (Nat × Nat)
  | 0, _ => []
  | fuel+1, x => (x,0) :: (p x).flatMap fun y =>
      (walks p fuel y).map (fun z => (z.1,z.2+1))

def Ordered (N : Nat) (p : Parents) := ∀ x < N, ∀ y ∈ p x, y < x

variable {p : Parents} {N x y c m fuel : Nat}

theorem legal (a : Ordered N p) : Legal (fun _ => False) (dag N p) :=
  ⟨⟨N,fun _ f => f⟩,id,fun x f y t => Or.inr ⟨Nat.lt_trans (a x f y t) f,a x f y t⟩⟩

theorem exactWalk (a : Ordered N p) (h : x < N) (l : x < fuel) :
    (c,m) ∈ walks p fuel x ↔ graph N p x c m := by
  induction fuel generalizing x m with
  | zero => omega
  | succ k ih =>
    have s : Separate (fun _ => False) none (dag N p) :=
      ⟨fun _ f => False.elim f,fun _ _ _ f => False.elim f⟩
    rw [graph,branch s h,walks,List.mem_cons,Prod.mk.injEq,List.mem_flatMap]
    apply or_congr_right
    constructor
    · rintro ⟨y,t,b⟩
      obtain ⟨⟨z,n⟩,g,e⟩ := List.mem_map.mp b
      have u := a _ h y t
      simp only [Prod.mk.injEq] at e
      obtain ⟨rfl,rfl⟩ := e
      exact ⟨y,t,n,(ih (by omega) (by omega)).mp g,rfl⟩
    · rintro ⟨y,t,n,g,rfl⟩
      have u := a _ h y t
      exact ⟨y,t,List.mem_map.mpr ⟨(c,n),(ih (by omega) (by omega)).mpr g,rfl⟩⟩

def pairs (N : Nat) (p : Parents) (x y : Nat) :=
  (walks p N x).flatMap fun u =>
    (walks p N y).filterMap fun v =>
      if u.1 = v.1 then some (u.1,u.2+v.2) else Option.none

theorem exactPairs (a : Ordered N p) (l : x < N) (r : y < N) :
    (c,m) ∈ pairs N p x y ↔ Sum (graph N p) [x,y] c m := by
  rw [pairs,List.mem_flatMap]
  constructor
  · rintro ⟨⟨i,j⟩,u,v⟩
    obtain ⟨⟨d,k⟩,s,e⟩ := List.mem_filterMap.mp v
    simp only at e
    split at e
    · simp only [Option.some.injEq,Prod.mk.injEq] at e
      obtain ⟨rfl,rfl⟩ := e
      subst d
      exact ⟨j,k,(exactWalk a l l).mp u,⟨k,0,(exactWalk a r r).mp s,rfl,rfl⟩,rfl⟩
    · contradiction
  · rintro ⟨j,_,t,⟨k,z,u,f,h⟩,e⟩
    change z=0 at f
    exact ⟨(c,j),(exactWalk a l l).mpr t,List.mem_filterMap.mpr
      ⟨(c,k),(exactWalk a r r).mpr u,by simp; omega⟩⟩

#print axioms exactPairs
end Walks
end Envelope

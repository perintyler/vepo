import ExitStep
namespace Envelope
namespace ForkExit
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}

def optimal (H : Row) (x c n : Nat) := H x c n ∧ ∀ m, H x c m → n≤m

def hit (H : Row) (i y x : Nat) := ∃ n, H y x n ∧ optimal H y i (n+1)

def floorAt (H : Row) (w : Word) (c n : Nat) :=
  Sum H w c n ∧ ∀ m, Sum H w c m → n≤m

theorem split (p : floorAt H (y::w) i n) :
    ∃ a b, optimal H y i a ∧ floorAt H w i b ∧ n=a+b := by
  obtain ⟨⟨a,b,u,v,rfl⟩,e⟩ := p
  exact ⟨a,b,⟨u,fun m r => Nat.le_of_add_le_add_right (e (m+b) ⟨m,b,r,v,rfl⟩)⟩,
    ⟨v,fun m r => Nat.le_of_add_le_add_left (e (a+m) ⟨a,m,u,r,rfl⟩)⟩,rfl⟩

theorem each (p : Sum G w j n) (v : column G H j i)
    (e : ∀ m, Sum H w i m → n≤m) (r : y∈w) : ∃ k, G y j k ∧ optimal H y i k := by
  induction w generalizing n with
  | nil => contradiction
  | cons x w ih =>
    obtain ⟨a,b,u,t,rfl⟩ := p
    rcases List.mem_cons.mp r with rfl|h
    · exact ⟨a,u,v _ _ u,fun m f => Nat.le_of_add_le_add_right
        (e (m+b) ⟨m,b,f,sumCol v t,rfl⟩)⟩
    exact ih t (fun m f => Nat.le_of_add_le_add_left (e (a+m) ⟨a,m,v _ _ u,f,rfl⟩)) h

theorem loss (p : floorAt H w i n) (e : ¬Sum A w i n) :
    ∃ y∈w, ∃ m, optimal H y i m ∧ ¬A y i m := by
  induction w generalizing n with
  | nil => exact (e p.1).elim
  | cons x w ih =>
    obtain ⟨a,b,u,v,rfl⟩ := split p
    by_cases g : A x i a
    · obtain ⟨y,r,h⟩ := ih v (fun f => e ⟨a,b,g,f,rfl⟩)
      exact ⟨y,List.mem_cons_of_mem _ r,h⟩
    exact ⟨x,by simp,a,u,g⟩

theorem saving (p : floorAt H w i n) (r : ∀ y∈w, hit H i y x) :
    ∃ m, Sum H w x m ∧ n=m+w.length := by
  induction w generalizing n with
  | nil => exact ⟨0,rfl,p.1⟩
  | cons y w ih =>
    obtain ⟨a,b,u,v,rfl⟩ := split p
    obtain ⟨m,t,e⟩ := r y (by simp)
    obtain ⟨k,g,c⟩ := ih v fun z h => r z (by simp [h])
    have := u.2 _ e.1
    have := e.2 _ u.1
    exact ⟨m+k,⟨m,k,t,g,rfl⟩,by simp;omega⟩

#print axioms each
#print axioms loss
#print axioms saving
end ForkExit
end Envelope

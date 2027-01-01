import PrivateChains
namespace Envelope
namespace Length
open Copies
variable {I : Nat → Prop} {H G : Row} {E : Extension} {B d k m i j n : Nat} {w : Word}
variable {x c : Nat} {b : Bool}

inductive Walk (k d : Nat) (keep : Bool) (x : Nat) : Nat → Nat → Prop
  | start : Walk k d keep x x 0
  | step {y z n : Nat} : Walk k d keep x y n → Edge k d keep y z →
      Walk k d keep x z (n+1)

def network (k d : Nat) (b : Bool) : Row :=
  fun x c n => x<d ∧ Walk k d b x c n

def Shape (k d : Nat) (b : Bool) (x c n : Nat) :=
  (c=port d x n ∧ n≤k+1) ∨
  (c=2*d ∧ b=true ∧ n=k+1) ∨
  ∃ j, j<d ∧ c=d+j ∧ n=price k j x

theorem depart (h : Shape k d b x (port d i m) n) (a : x<d) (f : i<d) :
    x=i ∧ n=m := by
  have := separate (n:=m) f
  rcases h with ⟨e,_⟩|⟨e,_⟩|⟨j,z,e,_⟩
  · exact injective a f e.symm
  · omega
  omega

theorem trace (a : x<d) (p : Walk k d b x c n) : Shape k d b x c n := by
  induction p with
  | start => exact .inl ⟨rfl,by omega⟩
  | step _ e ih =>
    cases e with
    | link f l =>
      obtain ⟨rfl,rfl⟩ := depart ih a f
      exact .inl ⟨rfl,by omega⟩
    | @rival i j f l =>
      obtain ⟨e,q⟩ := depart ih a f
      subst i
      exact .inr (.inr ⟨j,l,rfl,by unfold price at *;grind⟩)
    | special f l =>
      obtain ⟨_,q⟩ := depart ih a f
      exact .inr (.inl ⟨rfl,l,by omega⟩)

theorem onChain (a : x<d) (l : n≤k+1) : Walk k d b x (port d x n) n := by
  induction n with
  | zero => exact .start
  | succ n ih => exact .step (ih (by omega)) (.link a (by omega))

theorem paths (a : x<d) : network k d b x c n ↔ Shape k d b x c n := by
  refine ⟨fun t => trace a t.2,fun h => ⟨a,?_⟩⟩
  rcases h with ⟨rfl,l⟩|⟨rfl,e,rfl⟩|⟨j,f,rfl,rfl⟩
  · exact onChain a l
  · exact .step (onChain a (by omega)) (.special a e)
  have p : price k j x - 1 ≤ k+1 := by unfold price;grind
  have q : price k j x - 1 + 1 = price k j x := by unfold price;grind
  have t := Walk.step (onChain (b:=b) a p) (Edge.rival a f)
  rwa [q] at t

theorem netCap (k d b) : Bound (· < d) (network k d b) (roof k d) := by
  have e : 2*d < roof k d := by unfold roof;omega
  refine ⟨fun _ m => by omega,fun i j n t => ⟨t.1,?_⟩⟩
  rcases (paths t.1).mp t with ⟨rfl,m⟩|⟨rfl,_⟩|⟨_,_,rfl,_⟩
  · exact fits t.1 m
  · omega
  omega

#print axioms paths
#print axioms netCap
end Length
end Envelope

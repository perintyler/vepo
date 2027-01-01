import GraphEnds
namespace EndTrim
namespace Layers
namespace Graph
open scoped Classical
variable {m n g q x y i j k l : Nat} {xs ys : List Nat}
variable {G : Nat → Nat → Prop}

def zone (m : Nat) (f : Nat → Nat) (xs : List Nat) :=
  ∀ x∈xs, ∃ i<m, x=f i

theorem preimage {f : Nat → Nat} (h : zone m f xs) :
    ∃ ys : List Nat, (∀ i∈ys, i<m) ∧ xs=ys.map f := by
  induction xs with
  | nil => exact ⟨[],by simp,rfl⟩
  | cons x xs ih =>
    obtain ⟨i,y,rfl⟩ := h x List.mem_cons_self
    obtain ⟨v,b,rfl⟩ := ih (fun z u => h z (List.mem_cons_of_mem _ u))
    exact ⟨i::v,by simp [y];exact b,rfl⟩

def admissible (m g : Nat) (G : Nat → Nat → Prop) (xs : List Nat) :=
  (∀ x∈xs, valid m g G x) ∧ xs.Pairwise (fun a b => allowed m g G (b-a))

theorem splitZone (pick : xs∈picks n (shifts (stop m g))) (a : admissible m g G xs) :
    zone m (anchor m g) xs ∨ zone m (other m g) xs := by
  obtain ⟨_,u,t⟩ := interior.mp pick
  have z (x) (b : x∈xs) := (validLaw (t x b).1 (t x b).2).mp (a.1 _ b)
  cases xs with
  | nil => left;simp [zone]
  | cons x xs =>
    obtain ⟨y,_⟩ := List.pairwise_cons.mp u
    have p := (List.pairwise_cons.mp a.2).1
    rcases z x List.mem_cons_self with ⟨i,h,rfl⟩|⟨j,h,rfl⟩
    · left
      intro x b
      rcases z x b with l|⟨j,k,rfl⟩
      · exact l
      have f := separated (G:=G) (g:=g) h k
      exact False.elim (f.2 (p _ ((List.mem_cons.mp b).resolve_left (by omega))))
    right
    intro x b
    rcases z x b with ⟨i,k,rfl⟩|r
    · have f := separated (G:=G) (g:=g) k h
      have := y _ ((List.mem_cons.mp b).resolve_left (by omega))
      omega
    exact r

#print axioms splitZone
end Graph
end Layers
end EndTrim

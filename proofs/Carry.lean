import GreedyCube
namespace Atlas
namespace Tokens

def eval : List Nat → Nat
  | [] => 0
  | i::xs => 2^i+eval xs

def insert (i : Nat) : List Nat → List Nat
  | [] => [i]
  | j::xs =>
    if i<j then i::j::xs else
    if i=j then insert (i+1) xs else j::insert i xs

def collisions (i : Nat) : List Nat → Nat
  | [] => 0
  | j::xs =>
    if i<j then 0 else
    if i=j then collisions (i+1) xs+1 else collisions i xs

def normal : List Nat → List Nat
  | [] => []
  | i::xs => insert i (normal xs)

def cost : List Nat → Nat
  | [] => 0
  | i::xs => collisions i (normal xs)+cost xs

theorem account (i : Nat) (xs : List Nat) :
    eval (insert i xs)=2^i+eval xs ∧
    collisions i xs+(insert i xs).length=xs.length+1 := by
  induction xs generalizing i with
  | nil => simp [insert,eval,collisions]
  | cons j xs ih =>
    rw [insert,collisions,eval]
    by_cases a : i<j
    · simp [a,eval]
    by_cases b : i=j
    · subst j
      have t := ih (i+1)
      simp only [Nat.pow_succ] at t
      simp only [a,↓reduceIte,List.length_cons]
      omega
    have t := ih i
    simp only [a,b,↓reduceIte,List.length_cons,eval]
    omega

abbrev Asc (xs : List Nat) := xs.Pairwise (· < ·)

theorem above (i b : Nat) (xs : List Nat) (p : b<i) (q : ∀ j∈xs, b<j) :
    ∀ j∈insert i xs, b<j := by
  induction xs generalizing i with
  | nil => simpa [insert] using p
  | cons j xs ih =>
    rw [insert]
    have l := q j (by simp)
    have z := fun r (h : r∈xs) => q r (by simp [h])
    split
    · exact List.forall_mem_cons.mpr ⟨p,q⟩
    split
    · exact ih _ (by omega) z
    · exact List.forall_mem_cons.mpr ⟨l,ih _ p z⟩

theorem stable (i : Nat) {xs : List Nat} (h : Asc xs) : Asc (insert i xs) := by
  induction xs generalizing i with
  | nil => simp [insert,Asc]
  | cons j xs ih =>
    obtain ⟨a,b⟩ := List.pairwise_cons.mp h
    rw [insert]
    split
    · exact List.pairwise_cons.mpr ⟨List.forall_mem_cons.mpr
        ⟨by omega,fun k m => Nat.lt_trans (by omega) (a k m)⟩,h⟩
    split
    · exact ih _ b
    · exact List.pairwise_cons.mpr ⟨above _ _ _ (by omega) a,ih _ b⟩

theorem carry (xs : List Nat) :
    Asc (normal xs) ∧ eval (normal xs)=eval xs ∧
    cost xs+(normal xs).length=xs.length := by
  induction xs with
  | nil => simp [Asc,normal,cost]
  | cons i xs ih =>
    have a := account i (normal xs)
    rw [normal,cost,eval,List.length_cons]
    exact ⟨stable i ih.1,by rw [a.1,ih.2.1],by omega⟩

#print axioms carry
end Tokens
end Atlas

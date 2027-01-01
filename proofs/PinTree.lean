import PinJoin
namespace Pins
inductive Tree (V : Type)
  | stop
  | ask (v : V) (f : Bool → Tree V)

variable {V W : Type} {G : Graph V} {H : Graph W} {k l n : Nat}

def leaves : Tree V → Nat
  | .stop => 1
  | .ask _ f => leaves (f false) + leaves (f true)

def nodes : Tree V → Nat
  | .stop => 1
  | .ask _ f => nodes (f false) + nodes (f true) + 1

def index (x : Input V) : Tree V → Nat
  | .stop => 0
  | .ask v f => if x v then leaves (f false) + index x (f true) else index x (f false)

theorem address (x : Input V) (t : Tree V) : index x t < leaves t := by
  induction t with
  | stop => exact Nat.zero_lt_one
  | ask v f ih =>
    have := ih false
    have := ih true
    rw [index,leaves]
    split <;> omega

theorem full (t : Tree V) : nodes t + 1 = 2 * leaves t := by
  induction t with
  | stop => rfl
  | ask v f ih =>
    have := ih false
    have := ih true
    rw [leaves,nodes]
    omega

theorem branch {v : V} {f : Bool → Tree V} {x y : Input V}
    (h : index y (.ask v f) = index x (.ask v f)) :
    y v = x v ∧ index y (f (x v)) = index x (f (x v)) := by
  have := address x (f false)
  have := address y (f false)
  cases e : x v <;> cases d : y v <;> simp [index,e,d] at * <;> omega

def Closes (G : Graph V) (k : Nat) (t : Tree V) :=
  ∀ x, k ≤ credit G (fun y => index y t = index x t)

theorem treeLower {t : Tree V} (f : Family G k n) (h : Closes G k t) : n ≤ leaves t := by
  apply lower f
  refine ⟨fun i y => index y t = i,fun x => ⟨_,address x t,rfl⟩,?_⟩
  intro i _
  by_cases u : ∃ x, index x t = i
  · obtain ⟨x,rfl⟩ := u
    exact h x
  exact Nat.le_trans (h (fun _ => false))
    (subset (fun y m => False.elim (u ⟨y,m⟩)))

def raiseTree (f : V → W) (u : Tree W) : Tree V → Tree W
  | .stop => u
  | .ask v s => .ask (f v) (fun b => raiseTree f u (s b))

def both (t : Tree V) (u : Tree W) : Tree (Sum V W) :=
  raiseTree Sum.inl (raiseTree Sum.inr .stop u) t

theorem times (f : V → W) (u : Tree W) (t : Tree V) :
    leaves (raiseTree f u t) = leaves t * leaves u := by
  induction t with
  | stop => simp [raiseTree,leaves]
  | ask _ _ ih => simp [raiseTree,leaves,ih,Nat.add_mul]

theorem route (f : V → W) (u : Tree W) (t : Tree V) (x : Input W) :
    index x (raiseTree f u t) = index (x ∘ f) t * leaves u + index x u := by
  induction t with
  | stop => simp [raiseTree,index]
  | ask v s ih =>
    cases e : x (f v) <;> simp [raiseTree,index,ih,times,e,Nat.add_mul,Nat.add_assoc]

theorem bothSize (t : Tree V) (u : Tree W) : leaves (both t u) = leaves t * leaves u := by
  simp [both,times,leaves]

theorem combine {t : Tree V} {u : Tree W} (p : Closes G k t) (q : Closes H l u) :
    Closes (join G H) (k+l) (both t u) := by
  intro x
  apply Nat.le_trans (Nat.add_le_add (p (x ∘ Sum.inl)) (q (x ∘ Sum.inr)))
  have parts (y : Input (Sum V W)) (eq : index y (both t u) = index x (both t u)) :
      index (y ∘ Sum.inl) t = index (x ∘ Sum.inl) t ∧
      index (y ∘ Sum.inr) u = index (x ∘ Sum.inr) u := by
    simp only [both,route,times,leaves,index,Nat.mul_one,Nat.add_zero] at eq
    have a := address (x ∘ Sum.inr) u
    have b := address (y ∘ Sum.inr) u
    have div (c d e : Nat) (h : d < e) : (c*e+d)/e=c := by
      rw [Nat.add_comm,Nat.add_mul_div_right _ _ (by omega),Nat.div_eq_of_lt h,Nat.zero_add]
    have z := congrArg (fun j => j / leaves u) eq
    rw [div _ _ _ b,div _ _ _ a] at z
    rw [z] at eq
    exact ⟨z,Nat.add_left_cancel eq⟩
  exact accumulate (fun y h => (parts y h).1) (fun y h => (parts y h).2)

#print axioms treeLower
#print axioms combine
end Pins

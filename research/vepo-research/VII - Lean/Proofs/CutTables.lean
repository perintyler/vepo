import CutNetwork
namespace CutModel

abbrev Table := Bool → Bool → Int
abbrev Pair := Nat × Nat

structure File where
  i : Nat
  j : Nat
  tab : Table

def price (fs : List File) (x : Bits) : Int :=
  match fs with
  | [] => 0
  | f::gs => f.tab (x f.i) (x f.j) + price gs x

def key (f : File) : Pair := (min f.i f.j, max f.i f.j)

def atKey (f : File) (a b : Bool) :=
  if f.i ≤ f.j then f.tab a b else f.tab b a

def group (fs : List File) (p : Pair) (a b : Bool) : Int :=
  match fs with
  | [] => 0
  | f::gs => (if key f=p then atKey f a b else 0) + group gs p a b

def keys (fs : List File) := (fs.map key).eraseDups

def evalPairs (ks : List Pair) (F : Pair → Table) (x : Bits) : Int :=
  match ks with
  | [] => 0
  | p::ps => F p (x p.1) (x p.2) + evalPairs ps F x

theorem atKey_price (f : File) (x : Bits) :
    atKey f (x (key f).1) (x (key f).2)=f.tab (x f.i) (x f.j) := by
  by_cases e : f.i≤f.j
  · simp [atKey,key,e,Nat.min_eq_left e,Nat.max_eq_right e]
  have h : f.j≤f.i := by omega
  simp [atKey,key,e,Nat.min_eq_right h,Nat.max_eq_left h]

theorem insertPrice (f : File) (fs : List File) (x : Bits) (ks : List Pair)
    (n : ks.Nodup) :
    evalPairs ks (group (f::fs)) x =
      (if key f∈ks then f.tab (x f.i) (x f.j) else 0) + evalPairs ks (group fs) x := by
  induction ks with
  | nil => simp [evalPairs]
  | cons p ps ih =>
    obtain ⟨a,b⟩ := List.nodup_cons.mp n
    rw [evalPairs,evalPairs,ih b,group]
    simp only [List.mem_cons]
    by_cases e : key f=p
    · subst p
      simp [atKey_price,a,Int.add_assoc]
    simp only [e, false_or, ite_false]
    omega

theorem collect (fs : List File) (ks : List Pair) (n : ks.Nodup)
    (m : ∀ f∈fs, key f∈ks) (x : Bits) : evalPairs ks (group fs) x = price fs x := by
  induction fs with
  | nil =>
    clear m n
    induction ks with
    | nil => simp [evalPairs,price]
    | cons p ps ih => simpa [evalPairs,group] using ih
  | cons f fs ih =>
    rw [insertPrice f fs x ks n,ite_eq_left (m _ (by simp)),ih (fun g h => m g (by simp [h]))]
    rfl

theorem distinct (ks : List Pair) : ks.eraseDups.Nodup := by
  cases ks with
  | nil => simp
  | cons x ks =>
    rw [List.eraseDups_cons,List.nodup_cons]
    exact ⟨by simp,distinct _⟩
termination_by ks.length
decreasing_by exact Nat.lt_succ_of_le (List.length_filter_le ..)

theorem grouped (fs : List File) (x : Bits) :
    evalPairs (keys fs) (group fs) x=price fs x := by
  apply collect
  · exact distinct _
  intro f h
  simp [keys,List.mem_map_of_mem h]

#print axioms grouped
end CutModel

import CycleProduct
namespace Pins
namespace Lines

/- None is the marker. Every other line has arbitrary content distinct from it. -/
variable {A : Type}

def site (old new : A) (b : Bool) : List (Option A) :=
  if b then [some new,none,none] else [some old]

def source (p q r s g : A) (x y : Bool) :=
  site p q x ++ [some g] ++ site r s y

def target (A : Type) : List (Option A) := [none,none]

/-- Retain a common subsequence. Delete and insert the unmatched records. -/
def Cost (xs ys : List (Option A)) (d : Nat) :=
  ∃ z : List (Option A), z.Sublist xs ∧ z.Sublist ys ∧ d + 2*z.length = xs.length + ys.length

def price (x y : Bool) := if x=y then 5 else 3

theorem table (p q r s g : A) (x y : Bool) :
    Cost (source p q r s g x y) (target A) (price x y) ∧
    ∀ d, Cost (source p q r s g x y) (target A) d → price x y ≤ d := by
  constructor
  · cases x <;> cases y
    · exact ⟨[],List.nil_sublist _,List.nil_sublist _,rfl⟩
    · exact ⟨target A,(((List.Sublist.refl _).cons (some s)).cons (some g)).cons (some p),
        List.Sublist.refl _,rfl⟩
    · exact ⟨target A,((List.sublist_append_left (target A) [some g,some r]).cons (some q)),
        List.Sublist.refl _,rfl⟩
    · exact ⟨target A,((List.sublist_append_left (target A)
        [some g,some s,none,none]).cons (some q)),List.Sublist.refl _,rfl⟩
  · rintro d ⟨z,a,b,l⟩
    have h : z.length ≤ 2 := b.length_le
    cases x <;> cases y <;> simp [price,source,site,target] at l ⊢ <;> try omega
    cases z with
    | nil => simp at l; omega
    | cons v rest =>
      have e := a.subset (show v ∈ v::rest by simp)
      have f := b.subset (show v ∈ v::rest by simp)
      simp [target] at f
      simp [source,site,f] at e

variable {V : Type}

def total (x : Input V) (G : Graph V) :=
  (G.map fun e => price (x e.1) (x e.2)).sum

theorem identity (x : Input V) (G : Graph V) :
    total x G = 3*G.length + 2*defect G x := by
  classical
  unfold total defect count
  induction G with
  | nil => rfl
  | cons e G ih =>
    by_cases h : x e.1 = x e.2
    · simp [price,h] at *
      omega
    · simp [price,h] at *
      omega

theorem value {ms : List Nat} (h : Odd ms) :
    (∀ x, 3*ms.sum + 2*ms.length ≤ total x (graph ms)) ∧
    ∃ x, total x (graph ms) = 3*ms.sum + 2*ms.length := by
  obtain ⟨l,x,u⟩ := optimal h
  constructor
  · intro y
    rw [identity,edgeCount]
    have := l y
    omega
  · exact ⟨x,by rw [identity,edgeCount,u]⟩

theorem policy {ms : List Nat} (h : Odd ms) {n : Nat}
    (R : Nat → Input (Sites ms) → Prop)
    (all : ∀ x, ∃ i, i < n ∧ R i x)
    (close : ∀ i, i < n → ∃ x, total x (graph ms) ≤
      3*(graph ms).length + 2*credit (graph ms) (R i)) :
    bound ms ≤ n := by
  apply (exactTree h).2.2.2.1 n
  refine ⟨R,all,fun i l => ?_⟩
  obtain ⟨x,u⟩ := close i l
  rw [edgeCount] at u
  have := (value h).1 x
  omega

#print axioms table
#print axioms identity
#print axioms policy
end Lines
end Pins

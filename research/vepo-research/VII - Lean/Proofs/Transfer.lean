import Joint
namespace Cache
variable {X K Q A D M : Type}

/-- Rewards attach to event positions. Only selected hits pay. -/
def pay (reward : Nat → Nat) : List (Event X D) → Nat
  | [] => 0
  | e::es => (if e.2 then reward 0 else 0) + pay (fun n => reward (n+1)) es

def raw (f : X → K) : Except D X → Except D K
  | .error d => .error d
  | .ok x => .ok (f x)

def Earns (cap : Cap X) (input : List (Except D X)) (reward : Nat → Nat) (amount : Nat) :=
  ∃ trace : List (Event X D), trace.map Prod.fst = input ∧
    Plan cap [] trace ∧ pay reward trace = amount

theorem preserves (f : X → K) (trace : List (Event X D)) (reward : Nat → Nat) :
    (trace.map (encode f)).map Prod.fst = (trace.map Prod.fst).map (raw f) ∧
    pay reward (trace.map (encode f)) = pay reward trace := by
  induction trace generalizing reward with
  | nil => exact ⟨rfl,rfl⟩
  | cons e es ih =>
    obtain ⟨a,b⟩ := ih (fun n => reward (n+1))
    obtain ⟨r,flag⟩ := e
    cases r <;> simp only [List.map_cons,encode,raw,pay,a,b,and_self]

theorem earnings {src : Cap X} {dst : Cap K} (f : X → K)
    (slots : src.entries ≤ dst.entries) (bytes : src.bytes ≤ dst.bytes)
    (size : ∀ x, dst.weight (f x) ≤ src.weight x)
    {input : List (Except D X)} {reward : Nat → Nat} {amount : Nat}
    (h : Earns src input reward amount) :
    Earns dst (input.map (raw f)) reward amount := by
  obtain ⟨trace,rfl,ok,rfl⟩ := h
  obtain ⟨a,b⟩ := preserves f trace reward
  exact ⟨_,a,simulate slots bytes size ok,b⟩

/-- The query at each position may depend on the entire transcript so far.
    The acquisition trace itself is supplied and never suppressed. -/
def interact (obs : X → Q → A) (ask : M → Q) (update : M → Except D A → M) :
    M → List (Except D X) → List (Q × Except D A)
  | _, [] => []
  | m, x::xs =>
    let q := ask m
    let a := raw (fun y => obs y q) x
    (q,a) :: interact obs ask update (update m a) xs

theorem adaptive {f : X → K} (obs : X → Q → A) (dec : K → Q → A)
    (correct : ∀ x q, dec (f x) q = obs x q)
    (ask : M → Q) (update : M → Except D A → M)
    (m : M) (input : List (Except D X)) :
    interact dec ask update m (input.map (raw f)) = interact obs ask update m input := by
  induction input generalizing m with
  | nil => rfl
  | cons x xs ih => cases x <;> simp only [List.map_cons,interact,raw,correct,ih]

#print axioms earnings
#print axioms adaptive
end Cache

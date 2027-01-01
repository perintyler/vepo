import Words
namespace Cuts

variable {n d : Nat}
/-- The first bit and the last index of its initial run, including constants. -/
abbrev World (n : Nat) := Bool × Fin n
def label (w : World n) (i : Fin n) := if i ≤ w.2 then w.1 else !w.1

def partition (c i : Fin n) := decide (i ≤ c)

theorem family (hn : 0 < n) (a : Fin n → Bool) :
    (∃ c : Fin n, ∃ v : Bool → Bool, ∀ i, a i = v (partition c i)) ↔
      ∃ w : World n, ∀ i, a i = label w i := by
  constructor
  · rintro ⟨c,v,h⟩
    by_cases eq : v true = v false
    · refine ⟨(v false,⟨n-1,by omega⟩),fun i => ?_⟩
      rw [h]
      have le : i ≤ (⟨n-1,by omega⟩ : Fin n) := by change i.val ≤ n-1; omega
      simp [label,le]
      cases partition c i <;> simp [eq]
    · refine ⟨(v true,c),fun i => ?_⟩
      rw [h]
      by_cases le : i ≤ c
      · simp [label,partition,le]
      · have ne : v false = !(v true) := by
          cases t : v true <;> cases f : v false <;> simp_all
        simp [label,partition,le,ne]
  · rintro ⟨⟨b,c⟩,h⟩
    refine ⟨c,(fun x => if x then b else !b),fun i => ?_⟩
    rw [h]
    simp [partition,label]

theorem separate (hn : 0 < n) {w z : World n} (h : ∀ i, label w i = label z i) :
    w=z := by
  obtain ⟨b,t⟩ := w
  obtain ⟨c,u⟩ := z
  have bc := h ⟨0,hn⟩
  simp [label,Fin.le_def] at bc
  subst c
  have a := h t
  have e := h u
  by_cases p : t ≤ u
  · by_cases q : u ≤ t
    · rw [show t=u by omega]
    · simp [label,q] at e
  · simp [label,p] at a

def Fixed (s : Fin n → Prop) := ∀ w z : World n,
  (∀ i, s i → label w i = label z i) → w=z

theorem everySite (hn : 0 < n) (s : Fin n → Prop) :
    Fixed s ↔ ∀ i, s i := by
  refine ⟨fun fixed i => ?_,fun all _ _ h => separate hn (fun i => h i (all i))⟩
  apply Classical.byContradiction
  intro missing
  by_cases zero : i.val = 0
  · have eq := fixed (false,i) (true,⟨n-1,by omega⟩) (by
      intro j m
      have ne : j ≠ i := fun e => missing (e ▸ m)
      have a : ¬ j ≤ i := by omega
      have b : j ≤ (⟨n-1,by omega⟩ : Fin n) := by change j.val ≤ n-1; omega
      simp [label,a,b])
    simp at eq
  · let prev : Fin n := ⟨i.val-1,by omega⟩
    have eq := fixed (false,i) (false,prev) (by
      intro j m
      have ne : j ≠ i := fun e => missing (e ▸ m)
      have a : j ≤ i ↔ j ≤ prev := by change j.val ≤ i.val ↔ j.val ≤ i.val-1; omega
      simp [label,a])
    have k := congrArg Prod.snd eq
    change i=prev at k
    have : i.val = i.val-1 := congrArg Fin.val k
    omega

inductive Policy (n : Nat) : Nat → Type
  | stop : Policy n 0
  | ask {d : Nat} (i : Fin n) (next : Bool → Policy n d) : Policy n (d+1)

def trace (w : World n) : {d : Nat} → Policy n d → Binary.Word d
  | _, .stop => fun _ => false
  | _, .ask i f => Binary.start (label w i) (trace w (f (label w i)))

def solves (p : Policy n d) := ∀ w z, trace w p = trace z p → w=z

theorem responses {i : Fin n} {f : Bool → Policy n d} {w z}
    (e : trace w (.ask i f) = trace z (.ask i f)) :
    label w i = label z i ∧
    trace w (f (label w i)) = trace z (f (label z i)) := by
  constructor
  · simpa [trace,Binary.start] using congrFun e 0
  · funext j
    simpa [trace,Binary.start] using congrFun e j.succ

/-- First bit known. Interrogate a cut in a half-open dyadic interval. -/
def search (hn : 0 < n) (bit : Bool) (base : Nat) : (d : Nat) → Policy n d
  | 0 => .stop
  | d+1 =>
    let mid := base + 2^d
    if h : mid < n then
      .ask ⟨mid,h⟩ (fun b => search hn bit (if b=bit then mid else base) d)
    else .ask ⟨0,hn⟩ (fun _ => search hn bit base d)

theorem locate (hn : 0 < n) (bit : Bool) (base : Nat) (d : Nat) (i j : Fin n)
    (li : base ≤ i.val) (ui : i.val < base+2^d)
    (lj : base ≤ j.val) (uj : j.val < base+2^d)
    (e : trace (bit,i) (search hn bit base d) = trace (bit,j) (search hn bit base d)) :
    i=j := by
  induction d generalizing base with
  | zero => simp at ui uj; omega
  | succ d ih =>
    rw [Nat.pow_succ] at ui uj
    simp only [search] at e
    split at e
    · obtain ⟨resp,t⟩ := responses e
      simp only [label,Fin.le_def] at resp t
      by_cases a : base+2^d ≤ i.val <;> by_cases b : base+2^d ≤ j.val <;>
        simp [a,b] at resp t
      · exact ih (base+2^d) a (by omega) b (by omega) t
      · exact ih base li (by omega) lj (by omega) t
    · exact ih base li (by omega) lj (by omega) (responses e).2

def plan (hn : 0 < n) (d : Nat) : Policy n (d+1) :=
  .ask ⟨0,hn⟩ (fun b => search hn b 0 d)

theorem binarySearch (hn : 0 < n) (le : n ≤ 2^d) : solves (plan hn d) := by
  rintro ⟨b,i⟩ ⟨c,j⟩ e
  unfold plan at e
  obtain ⟨bit,h⟩ := responses e
  simp [label,Fin.le_def] at bit h
  subst c
  rw [locate hn b 0 d i j (by omega) (by omega) (by omega) (by omega) h]

theorem info {p : Policy n d} (h : solves p) : 2*n ≤ 2^d := by
  let l := List.finRange n
  let worlds := (l.map fun i => (false,i)) ++ (l.map fun i => (true,i))
  have part (b : Bool) : (l.map fun i => (b,i)).Nodup := by
    apply List.Pairwise.map _ _ (List.nodup_finRange n)
    exact fun i j ne e => ne (congrArg Prod.snd e)
  have nodup : worlds.Nodup := by
    apply List.nodup_append.mpr
    exact ⟨part false,part true,by simp⟩
  have nd : (worlds.map fun w => trace w p).Nodup := by
    apply List.Pairwise.map _ _ nodup
    exact fun i j ne e => ne (h i j e)
  have s := nd.length_le_of_subset (l₂:=Binary.words d) (fun w _ => Binary.all w)
  simp [worlds,l,Binary.count] at s
  omega

theorem depth (hn : 0 < n) : (∃ p : Policy n d, solves p) ↔ 2*n ≤ 2^d := by
  constructor
  · rintro ⟨p,h⟩; exact info h
  · intro le
    cases d with
    | zero => simp at le; omega
    | succ d =>
      rw [Nat.pow_succ] at le
      exact ⟨_,binarySearch hn (d:=d) (by omega)⟩

#print axioms family
#print axioms separate
#print axioms everySite
#print axioms binarySearch
#print axioms depth
end Cuts

import OrderFits
namespace Envelope
namespace OrderedDepth
open RankedFork
variable {ids w xs ys zs bs : Word} {a b i j x y c n m B d k e T : Nat} {q : Test} {v : Bool}

def tag : Word → Nat → Nat
  | [],_ => 0
  | a::ids,i => if a≤i then max (a+1) (tag ids i) else tag ids i

def Label (ids : Word) (a : Nat) := a=0 ∨ ∃ t∈ids, a=t+1

theorem valid : Label ids (tag ids i) ∧ tag ids i≤i+1 := by
  induction ids with
  | nil => simp [Label,tag]
  | cons x ids ih =>
    simp only [Label,tag,List.mem_cons] at *
    rcases ih with ⟨r,h⟩
    split
    · rw [Nat.max_def];split <;> grind
    grind

theorem threshold (m : a∈ids) : a≤i ↔ a+1≤tag ids i := by
  constructor
  · intro l
    induction ids with
    | nil => contradiction
    | cons x ids ih =>
      rw [tag]
      rcases List.mem_cons.mp m with rfl|v
      · rw [ite_eq_left l];omega
      specialize ih v
      split <;> omega
  have := valid (ids:=ids) (i:=i)
  omega

theorem compareTag (r : ∀ q, Cut ids q → q i=q j) : tag ids i≤tag ids j := by
  rcases (valid (ids:=ids) (i:=i)).1 with e|⟨a,m,w⟩
  · omega
  have b := r _ (.inr ⟨a,m,rfl⟩)
  have z : a≤i := (threshold m).mpr (by omega)
  have t : a≤j := by simpa [RankedFork.high,z] using b
  rw [w]
  exact (threshold m).mp t

theorem tagLaw : tag ids i=tag ids j ↔ ∀ q, Cut ids q → q i=q j := by
  constructor
  · rintro e t (⟨v,rfl⟩|⟨a,m,rfl⟩)
    · rfl
    rw [Bool.eq_iff_iff]
    simp only [RankedFork.high,decide_eq_true_eq,threshold m,e]
  intro v
  exact Nat.le_antisymm (compareTag v) (compareTag fun t m => (v t m).symm)

def insertKey (a : Nat) : Word → Word
  | [] => [a]
  | b::bs => if a=b then b::bs else if a<b then a::b::bs else b::insertKey a bs

def keys (ids : Word) := (ids.map Nat.succ).foldr insertKey [0]

theorem hasKey : i∈insertKey a bs ↔ i=a ∨ i∈bs := by
  induction bs with
  | nil => simp [insertKey]
  | cons b bs ih =>
    rw [insertKey]
    split <;> simp_all <;> grind

theorem keepsOrder (p : bs.Pairwise (· < ·)) : (insertKey a bs).Pairwise (· < ·) := by
  induction bs with
  | nil => simp [insertKey]
  | cons b bs ih =>
    obtain ⟨h,g⟩ := List.pairwise_cons.mp p
    rw [insertKey]
    split
    · exact p
    split
    · exact List.pairwise_cons.mpr ⟨by intro x m;rcases List.mem_cons.mp m with rfl|v
                                       · omega
                                       have := h x v;omega,p⟩
    refine List.pairwise_cons.mpr ⟨?_,ih g⟩
    intro x v
    rcases hasKey.mp v with rfl|s
    · omega
    exact h x s

theorem grid : (keys ids).Pairwise (· < ·) ∧ ∀ i, i∈keys ids ↔ Label ids i := by
  induction ids with
  | nil => simp [keys,Label]
  | cons x ids ih =>
    change (insertKey (x+1) (keys ids)).Pairwise (· < ·) ∧
      ∀ i, i∈insertKey (x+1) (keys ids) ↔ Label (x::ids) i
    refine ⟨keepsOrder ih.1,?_⟩
    intro i
    rw [hasKey,ih.2]
    simp [Label]
    grind

#print axioms tagLaw
#print axioms grid
end OrderedDepth
end Envelope

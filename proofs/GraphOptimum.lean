import GraphLower
namespace Envelope
namespace QueryDAG
open Copies Pricing SignedFace Cells
variable {m a j x y z i k n : Nat} {w : Word}

open Transcript

open Classical in
noncomputable def scan (m : Nat) : Word → Word → Tree Word Scalar.Reply Word
  | [],out => .stop (out.map (sink m))
  | i::is,out => .ask [0,twin m,i]
    (fun r => scan m is (if r (sink m i) 5 then i::out else out))

theorem length (m a : Nat) (xs out : Word) :
    (trace (reply m a) (scan m xs out)).length = xs.length := by
  induction xs generalizing out with
  | nil => rfl
  | cons x xs ih => simp [scan,trace,ih]

theorem scanLaw {xs out : Word} (h : xs ⊆ PrivateQuery.labels m) :
    j ∈ readout (reply m a) (scan m xs out) ↔
      ∃ i, j=sink m i ∧ (i ∈ out ∨ i ∈ xs ∧ a ≠ i) := by
  induction xs generalizing out with
  | nil => simp [scan,readout,eq_comm,and_comm]
  | cons i is ih =>
    rw [scan,readout,ih (fun _ t => h (List.mem_cons_of_mem _ t))]
    have z := probe (a:=a) (PrivateQuery.listed.mp (h (List.mem_cons_self (a:=i))))
    apply exists_congr
    intro r
    split <;> simp only [List.mem_cons] <;> grind

noncomputable def fixed (m : Nat) : Strategy :=
  fun _ _ => scan m (PrivateQuery.labels m) [Scalar.A m]

theorem upperBound (l : 0<m) :
    Accurate m (fixed m) ∧
    ∀ a, (trace (reply m a) (run (fixed m) m a)).length = m := by
  constructor
  · intro a _ i
    rw [run,fixed,scanLaw (fun _ t => t),minima l]
    simp [Scalar.names l,PrivateQuery.listed,Scalar.privateID]
  intro a
  rw [run,fixed,length,PrivateQuery.labels,List.length_range']

theorem optimum (l : 0<m) (k : Nat) :
    (∃ f : Strategy, Accurate m f ∧
      ∀ a ≤ m, (trace (reply m a) (run f m a)).length ≤ k) ↔ m ≤ k := by
  constructor
  · rintro ⟨f,h,y⟩
    exact Nat.le_trans (lowerBound l h) (y _ (Nat.zero_le _))
  exact fun h => ⟨_,(upperBound l).1,fun a _ => by rw [(upperBound l).2 a];exact h⟩

theorem count (m : Nat) : (retained (book m) (pairSet m)).length = m+2 := by
  have d : ((List.range (N m)).map diag).filter
      (fun e => (pairSet m).all (e.input.contains ·)) = [] := by
    apply List.eq_nil_iff_forall_not_mem.mpr
    intro e h
    obtain ⟨t,r⟩ := List.mem_filter.mp h
    obtain ⟨x,_,rfl⟩ := List.mem_map.mp t
    simp [pairSet,diag,twin] at r
    omega
  have c : ((Scalar.saved m).map (hidden m)).filter
      (fun e => (pairSet m).all (e.input.contains ·)) = (Scalar.saved m).map (hidden m) := by
    apply List.filter_eq_self.mpr
    intro e h
    obtain ⟨v,g,rfl⟩ := List.mem_map.mp h
    obtain ⟨r,t,_⟩ := pair (m:=m) (hasZero g)
    simp [pairSet,hidden,r,t]
  unfold Pricing.retained book
  rw [List.filter_append,d,c]
  simp [Scalar.saved,PrivateQuery.labels]

def grade (m x : Nat) :=
  if x<N m then 0 else if x<2*N m then 1 else if x<3*N m then 2 else 3

theorem jump (h : Arc m a x y) : grade m x < grade m y := by
  cases h <;> simp only [vis,hub,tip,sink,grade] at * <;> grind

theorem depth (h : Route m a x y n) : n ≤ 3 := by
  have l : n ≤ grade m y := by
    induction h with
    | start => exact Nat.zero_le _
    | step _ e ih => have := jump e;omega
  unfold grade at l
  grind

#print axioms depth
#print axioms optimum
#print axioms count
end QueryDAG
end Envelope

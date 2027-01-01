import ScalarTest
namespace Envelope
namespace Scalar
open Copies Cells SignedFace Pricing
variable {m a i j k n x : Nat} {w : Word}

open Transcript

abbrev Strategy := List Seed → (Word → Nat → Prop) → Tree Word Reply Word
def run (f : Strategy) (m a : Nat) := f (saved m) (totals m a)
def Accurate (m : Nat) (f : Strategy) :=
  ∀ a ≤ m, ∀ i, i ∈ readout (reply m a) (run f m a) ↔ Goal m a i

open Classical in
noncomputable def tag (m : Nat) (w : Word) : Nat :=
  if h : ∃ i n, reply m 0 w i n then h.choose else 0

theorem hit (h : reply m 0 w ≠ reply m i w) : tag m w = i := by
  have d : ∃ n, reply m 0 w i n :=
    Classical.byContradiction fun e => h (insulated e)
  have y : ∃ j n, reply m 0 w j n := ⟨i,d⟩
  obtain ⟨_,_,b⟩ := d
  obtain ⟨_,_,p⟩ := y.choose_spec
  rw [tag,dite_eq_left y]
  exact (unique p b).1

theorem lowerBound {f : Strategy} (l : 0 < m) (h : Accurate m f) :
    m ≤ (trace (reply m 0) (run f m 0)).length := by
  have apart (i : Nat) (y : i ∈ PrivateQuery.labels m) :
      readout (reply m 0) (run f m 0) ≠ readout (reply m i) (run f m 0) := by
    obtain ⟨p,q⟩ := PrivateQuery.listed.mp y
    have r := (h 0 (Nat.zero_le _) i).mpr ((names l).mpr
      (Or.inr ⟨⟨p,q⟩,Ne.symm (Nat.ne_of_gt p)⟩))
    intro e
    have z : run f m i = run f m 0 := by simp [run,sameTotals]
    rw [e,← z] at r
    have g := (names l).mp ((h i q i).mp r)
    unfold A at g
    omega
  have z := Transcript.count (reply m 0) (reply m) (run f m 0) (PrivateQuery.labels m)
    (tag m) List.nodup_range' (fun _ _ _ e => hit e) apart
  simpa [PrivateQuery.labels] using z

open Classical in
noncomputable def scan : Word → Word → Tree Word Reply Word
  | [],out => .stop out
  | i::is,out => .ask [0,0,i] (fun r => scan is (if r i 2 then i::out else out))

theorem length (m a : Nat) (xs out : Word) :
    (trace (reply m a) (scan xs out)).length = xs.length := by
  induction xs generalizing out with
  | nil => rfl
  | cons x xs ih => simp [scan,trace,ih]

theorem scanLaw {xs out : Word} (h : xs ⊆ PrivateQuery.labels m) :
    i ∈ readout (reply m a) (scan xs out) ↔ i ∈ out ∨ i ∈ xs ∧ a ≠ i := by
  induction xs generalizing out with
  | nil => simp [scan,readout]
  | cons j js ih =>
    rw [scan,readout,ih (fun _ t => h (List.mem_cons_of_mem _ t))]
    have z := test (a:=a) (PrivateQuery.listed.mp (h (List.mem_cons_self (a:=j))))
    split <;> simp only [List.mem_cons] <;> grind

noncomputable def fixed (m : Nat) : Strategy := fun _ _ => scan (PrivateQuery.labels m) [A m]

theorem upperBound (l : 0<m) :
    Accurate m (fixed m) ∧
    ∀ a, (trace (reply m a) (run (fixed m) m a)).length = m := by
  constructor
  · intro a _ i
    rw [run,fixed,scanLaw (fun _ t => t),names l]
    simp [PrivateQuery.listed,privateID]
  intro a
  rw [run,fixed,length,PrivateQuery.labels,List.length_range']

theorem optimum (l : 0<m) (k : Nat) :
    (∃ f : Strategy, Accurate m f ∧
      ∀ a ≤ m, (trace (reply m a) (run f m a)).length ≤ k) ↔ m ≤ k := by
  constructor
  · rintro ⟨f,h,y⟩
    exact Nat.le_trans (lowerBound l h) (y _ (Nat.zero_le _))
  exact fun h => ⟨_,(upperBound l).1,fun a _ => by rw [(upperBound l).2 a];exact h⟩

#print axioms optimum
end Scalar
end Envelope

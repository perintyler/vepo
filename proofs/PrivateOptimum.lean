import PrivateLower
namespace Envelope
namespace PrivateQuery
open Copies Cells Pricing SignedFace
variable {m a i j k n x : Nat} {w : Word}

open Transcript

theorem names (l : 2 ≤ m) :
    Goal m a i ↔ i ∈ labels m ∧ a ≠ i := by
  constructor
  · rintro ⟨z,p,e,b⟩
    have t := (available a).mp p
    refine ⟨t,fun r => ?_⟩
    subst a
    exact (lost l t).2 ⟨z,p,e,b⟩
  rintro ⟨t,v⟩
  refine ⟨2,(available a).mpr t,by simp [value a t,v],fun j y => ?_⟩
  rw [value a ((available a).mp y)]
  split <;> decide

theorem probe (t : i ∈ labels m) : reply m a [i,i] i 4 ↔ a ≠ i := by
  obtain ⟨p,y⟩ := listed.mp t
  have z := Nat.ne_of_gt p
  constructor
  · rintro ⟨_,s,_⟩ rfl
    simp [Sum,data,fee,z,p,y] at s
  intro e
  refine ⟨by simp,by simp [Sum,data,fee,z,p,y,e],fun j n h => ?_⟩
  simp [Sum,data,fee,z] at h
  unfold Before
  grind

open Classical in
noncomputable def scan : Word → Word → Tree Word Reply Word
  | [],out => .stop out
  | i::is,out => .ask [i,i] (fun r => scan is (if r i 4 then i::out else out))

theorem length (m a : Nat) (xs out : Word) :
    (trace (reply m a) (scan xs out)).length = xs.length := by
  induction xs generalizing out with
  | nil => rfl
  | cons x xs ih => simp [scan,trace,ih]

theorem scanLaw {xs out : Word} (h : xs ⊆ labels m) :
    i ∈ readout (reply m a) (scan xs out) ↔ i ∈ out ∨ i ∈ xs ∧ a ≠ i := by
  induction xs generalizing out with
  | nil => simp [scan,readout]
  | cons j js ih =>
    rw [scan,readout,ih (fun _ t => h (List.mem_cons_of_mem _ t))]
    have z := probe (a:=a) (h (List.mem_cons_self (a:=j)))
    split <;> simp only [List.mem_cons] <;> grind

noncomputable def fixed (m : Nat) : Strategy := fun _ => scan (labels m) []

theorem upperBound (l : 2 ≤ m) :
    Accurate m (fixed m) ∧
    ∀ a, (trace (reply m a) (fixed m (saved m))).length = m := by
  constructor
  · intro a _ i
    rw [fixed,scanLaw (fun _ t => t),names l]
    simp
  intro a
  rw [fixed,length,labels,List.length_range']

theorem optimum (l : 2 ≤ m) (k : Nat) :
    (∃ f : Strategy, Accurate m f ∧
      ∀ a ≤ m, (trace (reply m a) (f (saved m))).length ≤ k) ↔ m ≤ k := by
  constructor
  · rintro ⟨f,h,y⟩
    exact Nat.le_trans (lowerBound l h) (y _ (Nat.zero_le _))
  exact fun h => ⟨_,(upperBound l).1,fun a _ => by rw [(upperBound l).2 a];exact h⟩

#print axioms optimum
end PrivateQuery
end Envelope

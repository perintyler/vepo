import Columns
import Repeated
namespace Envelope
namespace Cells
open Repeated
variable {I : Nat → Prop} {H G : Row} {w : Word} {x c n : Nat}

def Active (I : Nat → Prop) (H : Row) (x c : Nat) :=
  ∃ w, Over I w ∧ Picks H w c ∧ x ∈ w

/-- Candidate-local obligations relative to the ID and score function. -/
def Fits (I : Nat → Prop) (H G : Row) (c : Nat) :=
  ∀ w, Over I w → 2 ≤ w.length →
    (∀ n, Best H w c n → Sum G w c n) ∧
    (∀ n, Sum G w c n → ∃ d m, Best H w d m ∧ Before m d n c)

theorem columnTest : Pure I H G ↔ ∀ c, Fits I H G c := by
  constructor
  · intro a c w o l
    refine ⟨fun n t => ((a w o l c n).mp t).1,fun n s => ?_⟩
    obtain ⟨d,m,b⟩ := attain s
    exact ⟨d,m,(a w o l d m).mpr b,b.2 c n s⟩
  intro a w o l
  have hg : Improves H G w := by
    intro c n s
    obtain ⟨d,m,b⟩ := attain s
    exact ⟨d,m,(a d w o l).1 m b,b.2 c n s⟩
  have gh : Improves G H w := by
    intro c n s
    obtain ⟨d,m,b,t⟩ := (a c w o l).2 n s
    exact ⟨d,m,b.1,t⟩
  exact fun _ _ => ⟨transfer hg gh,transfer gh hg⟩

theorem sameSum (h : ∀ i m, H i c m ↔ G i c m) :
    Sum H w c n ↔ Sum G w c n := by
  induction w generalizing n with
  | nil => rfl
  | cons i is ih => simp only [Sum,h,ih]

theorem replace (a : Fits I H G c) {R : Row} (h : ∀ i m, R i c m ↔ G i c m) :
    Fits I H R c := by
  intro v o l
  simp only [sameSum h]
  exact a v o l

theorem splice (donor : Nat → Row) (eq : ∀ c, Pure I H (donor c)) :
    Pure I H (fun i c m => donor c i c m) :=
  columnTest.mpr fun c => replace (columnTest.mp (eq c) c) (fun _ _ => Iff.rfl)

theorem site (s : Sum H w c n) (m : x ∈ w) : ∃ k, H x c k ∧ k ≤ n := by
  induction w generalizing n with
  | nil => simp at m
  | cons y ys ih =>
    obtain ⟨a,b,h,t,e⟩ := s
    rcases List.mem_cons.mp m with rfl|z
    · exact ⟨a,h,by omega⟩
    obtain ⟨k,p,l⟩ := ih t z
    exact ⟨k,p,by omega⟩

theorem forced (eq : Pure I H G) (a : Active I H x c) : ∃ n, G x c n := by
  obtain ⟨v,o,⟨l,m,s⟩,z⟩ := a
  obtain ⟨k,p,_⟩ := site ((eq v o l c m).mp s).1 z
  exact ⟨k,p⟩

def trim (I : Nat → Prop) (H : Row) : Row := fun x c n =>
  Active I H x c ∧ H x c n ∧ ∀ m, H x c m → n ≤ m

theorem subSum {R : Row} (sub : ∀ i j m, R i j m → H i j m) (s : Sum R w c n) :
    Sum H w c n := by
  induction w generalizing n with
  | nil => exact s
  | cons x xs ih =>
    obtain ⟨a,b,p,t,e⟩ := s
    exact ⟨a,b,sub _ _ _ p,ih t,e⟩

theorem preserve (I : Nat → Prop) (H : Row) : Pure I H (trim I H) := by
  apply columnTest.mpr
  intro c w o l
  have sub : ∀ x c n, trim I H x c n → H x c n := fun _ _ _ a => a.2.1
  constructor
  · intro n t
    have h : ∀ x ∈ w, ∀ m, H x c m → ∃ k, trim I H x c k ∧ k ≤ m := by
      intro x e m r
      obtain ⟨k,s,u⟩ := least (p:=H x c) ⟨m,r⟩
      exact ⟨k,⟨⟨w,o,⟨l,n,t⟩,e⟩,s,u⟩,u m r⟩
    have shorten : ∀ v, (∀ x ∈ v, x ∈ w) → ∀ m, Sum H v c m →
        ∃ k, Sum (trim I H) v c k ∧ k ≤ m := by
      intro v
      induction v with
      | nil => exact fun _ _ s => ⟨_,s,Nat.le_refl _⟩
      | cons x xs ih =>
        rintro inc m ⟨a,b,p,q,e⟩
        obtain ⟨i,r,u⟩ := h x (inc x (by simp)) _ p
        obtain ⟨j,f,g⟩ := ih (fun y z => inc y (by simp [z])) _ q
        exact ⟨i+j,⟨i,j,r,f,rfl⟩,by omega⟩
    obtain ⟨k,s,b⟩ := shorten w (fun _ z => z) n t.1
    have := t.2 _ _ (subSum sub s)
    unfold Before at this
    rwa [show n=k by omega]
  · intro n s
    have u := subSum sub s
    obtain ⟨d,m,t⟩ := attain u
    exact ⟨d,m,t,t.2 _ _ u⟩

theorem leastSupport :
    (∃ n, trim I H x c n) ↔ ∀ G, Pure I H G → ∃ n, G x c n := by
  constructor
  · rintro ⟨_,a,_⟩ G eq
    exact forced eq a
  · exact fun t => t _ (preserve I H)

#print axioms columnTest
#print axioms splice
#print axioms preserve
#print axioms leastSupport
end Cells
end Envelope

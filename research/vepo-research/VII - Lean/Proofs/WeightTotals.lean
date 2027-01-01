import WeightCharge
namespace Envelope
namespace ForkWeight
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit

theorem addTotal (f g : Nat → Nat) :
    total w (fun a => f a+g a)=total w f+total w g := by
  induction w with
  | nil => rfl
  | cons a w ih => simp only [stepTotal,ih];omega

theorem constTotal : total w (fun _ => n)=w.length*n := by
  induction w with
  | nil => simp
  | cons a w ih => rw [stepTotal,ih,List.length_cons,Nat.succ_mul];omega

theorem swap (f : Nat → Nat → Nat) :
    total ids (fun y => total w (f y))=total w (fun a => total ids (fun y => f y a)) := by
  induction ids with
  | nil => simp [constTotal]
  | cons x ids ih => simp only [stepTotal,ih,addTotal]

theorem leTotal {f g : Nat → Nat} (p : ∀ x∈w, f x≤g x) : total w f≤total w g := by
  induction w with
  | nil => exact Nat.le_refl _
  | cons x w ih =>
    rw [stepTotal,stepTotal]
    exact Nat.add_le_add (p x List.mem_cons_self) (ih fun _ h => p _ (List.mem_cons_of_mem _ h))

theorem atLeast {f : Nat → Nat} (r : a∈w) : f a≤total w f := by
  induction w with
  | nil => contradiction
  | cons x w ih =>
    rw [stepTotal]
    rcases List.mem_cons.mp r with rfl|r
    · omega
    have := ih r
    omega

def mark (u : Word) (a : Nat) := if a∈u then 1 else 0

theorem marksTotal : total w (mark u)=(w.filter (fun a => decide (a∈u))).length := by
  induction w with
  | nil => rfl
  | cons x w ih =>
    rw [stepTotal,ih,List.filter_cons]
    by_cases h : x∈u <;> simp [mark,h,Nat.add_comm]

theorem allBut (f : Nat → Nat) (d : w.Nodup) (p : ∀ y∈w, y≠a → 1≤f y) :
    w.length≤total w f+1 := by
  have g : total w (fun _ => 1)≤total w (fun y => f y+mark [a] y) := by
    apply leTotal
    intro y h
    by_cases e : y=a
    · simp [e,mark]
    have := p _ h e
    omega
  have u : (w.filter (fun y => decide (y∈[a]))).length≤[a].length :=
    (d.sublist List.filter_sublist).length_le_of_subset fun _ v =>
      of_decide_eq_true (List.mem_filter.mp v).2
  rw [addTotal,marksTotal,constTotal,Nat.mul_one] at g
  simp only [List.length_cons,List.length_nil] at u
  omega

#print axioms swap
#print axioms allBut
end ForkWeight
end Envelope

import KernelLaw
namespace Envelope
namespace Kernel
open Copies Binary Length
variable {w : Word} {i j x y z c d m n k : Nat}

def sigma : Nat → (Nat → Int) → Int
  | 0,_ => 0
  | n+1,f => sigma n f + f n

variable {f g : Nat → Int}

theorem congr (e : ∀ i, i<n → f i=g i) : sigma n f = sigma n g := by
  induction n with
  | zero => rfl
  | succ n ih =>
    rw [sigma,sigma,ih (fun i l => e i (by omega)),e n (by omega)]

theorem constant (n : Nat) (a : Int) : sigma n (fun _ => a) = n*a := by
  induction n with
  | zero => simp [sigma]
  | succ n ih => rw [sigma,ih];grind

theorem plus (n) (f g : Nat → Int) :
    sigma n (fun i => f i + g i) = sigma n f + sigma n g := by
  induction n with
  | zero => rfl
  | succ n ih => rw [sigma,ih,sigma,sigma];omega

theorem times (n) (a : Int) (f : Nat → Int) :
    sigma n (fun i => a * f i) = a * sigma n f := by
  induction n with
  | zero => simp [sigma]
  | succ n ih => rw [sigma,ih,sigma];grind

theorem timesR (n) (a : Int) (f : Nat → Int) :
    sigma n (fun i => f i * a) = sigma n f * a := by
  rw [Int.mul_comm (sigma ..),← times]
  exact congr (fun _ _ => Int.mul_comm ..)

theorem minus (n) (f : Nat → Int) :
    sigma n (fun i => -f i) = -sigma n f := by
  induction n with
  | zero => rfl
  | succ n ih => rw [sigma,ih,sigma];omega

theorem flip (m n) (f : Nat → Nat → Int) :
    sigma m (fun i => sigma n (f i)) = sigma n (fun j => sigma m (fun i => f i j)) := by
  induction m with
  | zero => simp [sigma,constant]
  | succ m ih =>
    rw [sigma,ih,← plus]
    rfl

theorem segment (m n) (f : Nat → Int) :
    sigma (m+n) f = sigma m f + sigma n (fun i => f (m+i)) := by
  induction n with
  | zero => simp [sigma]
  | succ n ih => rw [← Nat.add_assoc,sigma,ih,sigma];omega

theorem single (n i) (f : Nat → Int) :
    sigma n (fun j => if j=i then f j else 0) = if i<n then f i else 0 := by
  induction n with
  | zero => simp [sigma]
  | succ n ih =>
    rw [sigma,ih]
    split <;> split <;> split <;> grind

theorem counted (o : Over (· < d) w) (f : Nat → Int) :
    (w.map f).sum = sigma d (fun i => f i * (w.count i : Int)) := by
  induction w with
  | nil => simp [constant]
  | cons x w ih =>
    rw [List.map_cons,List.sum_cons,ih (fun _ m => o _ (List.mem_cons_of_mem _ m))]
    have a := single d x f
    rw [ite_eq_left (o x (by simp))] at a
    rw [← a,← plus]
    apply congr
    intro i _
    simp only [List.count_cons,beq_iff_eq]
    split <;> split <;> grind

theorem countAll (o : Over (· < d) w) : (w.length : Int) = sigma d (fun i => w.count i) := by
  have t := counted o (fun _ => 1)
  have e (v : Word) : (v.map (fun _ => (1 : Int))).sum = v.length := by
    induction v with
    | nil => rfl
    | cons x u ih => rw [List.map_cons,List.sum_cons,ih,List.length_cons];omega
  simpa [e] using t

#print axioms counted
#print axioms countAll

end Kernel
end Envelope

import ForkBoundary
namespace Envelope
namespace Competition
open Prefix MaxKey Copies Residual
variable {H : Row} {I : Nat → Prop} {u v w z : Word} {i j m n B : Nat}

def copies (u : Word) : Nat → Word
  | 0 => []
  | n+1 => u ++ copies u n

theorem price (u : Word) (m i : Nat) : cost H (copies u m) i = m * cost H u i := by
  induction m with
  | zero => simp [copies,cost]
  | succ m ih => rw [copies,added,ih,Nat.succ_mul,Nat.add_comm]

theorem legal (a : Over I u) (m : Nat) : Over I (copies u m) := by
  induction m with
  | zero => simp [copies,Over]
  | succ _ ih => exact overAppend a ih

theorem together (u w : Word) (m : Nat) :
    (copies (u++w) m).Perm (copies u m ++ copies w m) := by
  induction m with
  | zero => simp [copies]
  | succ m ih =>
    simp only [copies,List.append_assoc]
    exact List.Perm.append_left u ((List.Perm.append_left w ih).trans
      (List.perm_append_comm_assoc _ _ _))

theorem power (p : Picks H w i) : Picks H (copies w (m+1)) i := by
  induction m with
  | zero => simpa [copies]
  | succ m ih => exact both p ih

theorem exchange (a : Over I u) (b : Over I v) (t : OldOnly H I u v)
    (o : Over I w) (m : Nat) :
    Picks H (copies u m ++ w) i ↔ Picks H (copies v m ++ w) i := by
  induction m generalizing w with
  | zero => rfl
  | succ m ih =>
    simp only [copies,List.append_assoc]
    rw [t _ (overAppend (legal a m) o) i]
    exact (permPick (List.perm_append_comm_assoc ..)).trans
      ((ih (overAppend b o)).trans (permPick (List.perm_append_comm_assoc ..)))

#print axioms exchange
end Competition
end Envelope

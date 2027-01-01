import Groups
namespace Groups

def block (k g h : Nat) := List.replicate h (k+1) ++ List.replicate (g-h) k
def Pack (t k g h : Nat) := Plan t (block k g h)

theorem base {t k g h} (bound : h ≤ g) (ok : g=0 ∨ k=1 ∧ h=0) (room : k*g+h ≤ 2^t) :
    Pack t k g h := by
  have nil : Plan t [] := by
    clear room
    induction t with
    | zero => exact .stop (by simp)
    | succ _ ih => exact .ask .nil ih ih
  rcases ok with rfl|⟨rfl,rfl⟩
  · have : h=0 := by omega
    simpa [Pack,block,this] using nil
  · simpa [Pack,block] using fill (g:=g) nil (by simpa using room)

theorem pad {t k g h j n} (p : Pack t j n 0)
    (a : h ≤ g) (b : g ≤ n) (c : k ≤ j) (d : h=0 ∨ k+1 ≤ j) :
    Pack t k g h := by
  have y : Plan t (List.replicate n j) := by simpa [Pack,block] using p
  apply shrink y
  apply fits
  · simp [block]; omega
  · intro i m
    simp [block,List.mem_replicate] at m
    omega

theorem peelAll (n k : Nat) :
    Cut (List.replicate n (k+1)) (List.replicate n 1) (List.replicate n k) := by
  induction n with
  | zero => exact .nil
  | succ _ ih => simp only [List.replicate_succ]; exact .peel ih

theorem repSum (n k : Nat) : (List.replicate n k).sum=n*k := by
  induction n with
  | zero => simp
  | succ _ ih => rw [List.replicate_succ,List.sum_cons,ih,Nat.succ_mul,Nat.add_comm]

theorem weight {g h} (k : Nat) (a : h ≤ g) : (block k g h).sum=k*g+h := by
  simp only [block,List.sum_append,repSum]
  rw [Nat.mul_add,Nat.mul_one,Nat.sub_mul,Nat.mul_comm k g]
  have := Nat.mul_le_mul_right k a
  omega

theorem step {t k g h x y e} (a : h ≤ y) (b : e ≤ x) (z : y+x=g)
    (s : Pack t (k+1) y h) (r : Pack t k x e)
    (room : (k+1)*y+h+(x-e) ≤ 2^t) :
    Pack (t+1) (k+1) g h := by
  have sp : Plan t (block (k+1) y h ++ List.replicate (x-e) 1) :=
    fill s (by rw [weight _ a]; exact room)
  have q := append (goRight (List.replicate e (k+1))) (peelAll (x-e) k)
  have l := append (goLeft (block (k+1) y h)) q
  have eq : block (k+1) y h ++ (List.replicate e (k+1) ++ List.replicate (x-e) (k+1))
      = block (k+1) g h := by
    unfold block
    rw [List.append_assoc,← repeatAdd,← repeatAdd,show y-h+(e+(x-e))=g-h by omega]
  rw [eq] at l
  exact .ask l sp r

#print axioms base
#print axioms pad
#print axioms step
end Groups

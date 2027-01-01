import IncidencePrime
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}
namespace Plane
variable {p u v z r s : Nat}

def eval (p i x : Nat) := (i/p*x+i%p)%p
def hits (p : Nat) : Graph := fun i j => eval p i (j/p)=j%p

theorem diff (a : i/p<j/p) (e : eval p i x=eval p j x) :
    i%p%p=((j/p-i/p)*x+j%p)%p := by
  apply cancel (a:=i/p*x)
  unfold eval at e
  have u : (j/p-i/p)*x+i/p*x=j/p*x := by
    rw [← Nat.add_mul,Nat.sub_add_cancel (Nat.le_of_lt a)]
  rw [Nat.add_comm (i%p),Nat.add_right_comm,u]
  exact e

theorem intersect (h : Prime p) (l : j<p*p) (a : i/p<j/p)
    (u : x<p) (v : y<p) (e : eval p i x=eval p j x) (f : eval p i y=eval p j y) :
    x=y := by
  have top : j/p<p := (Nat.div_lt_iff_lt_mul (show 0<p by have := h.1;omega)).mpr l
  exact inj (d:=j/p-i/p) h (Nat.sub_pos_of_lt a) (Nat.lt_of_le_of_lt (Nat.sub_le ..) top) u v
    (cancel ((diff a e).symm.trans (diff a f)))

theorem recover (a : i/p=j/p) (b : i%p=j%p) : i=j := by
  have e := Nat.mod_add_div i p
  rw [a,b,Nat.mod_add_div] at e
  exact e.symm

theorem thin (h : Prime p) : Thin (p*p) (hits p) := by
  intro i l j m ne x u y v a b c d
  have z : 0<p := by have := h.1;omega
  have e : eval p i (x/p)=eval p j (x/p) := Eq.trans a (Eq.symm c)
  have f : eval p i (y/p)=eval p j (y/p) := Eq.trans b (Eq.symm d)
  have s := (Nat.div_lt_iff_lt_mul z).mpr u
  have t := (Nat.div_lt_iff_lt_mul z).mpr v
  have g : x/p=y/p := by
    by_cases r : i/p=j/p
    · unfold eval at e
      rw [r,Nat.add_comm _ (i%p),Nat.add_comm _ (j%p)] at e
      exact False.elim (ne (recover r (by simpa using cancel e)))
    rcases Nat.lt_or_gt_of_ne r with q|q
    · exact intersect h m q s t e f
    exact intersect h l q s t e.symm f.symm
  apply recover g
  unfold hits at a b
  rw [g] at a
  exact a.symm.trans b

#print axioms thin
end Plane
end Incidence
end Rewire
end Envelope
